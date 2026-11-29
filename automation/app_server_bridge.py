"""Durable Codex App Server thread/turn client for the PCB controller."""
from __future__ import annotations

import json
import os
from pathlib import Path
import queue
import subprocess
import threading
import time


class BridgeError(RuntimeError):
    pass


def _write_atomic(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + f".{os.getpid()}.{threading.get_ident()}.tmp")
    temporary.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    try:
        for attempt in range(8):
            try:
                os.replace(temporary, path)
                return
            except PermissionError:
                if attempt == 7:
                    raise
                time.sleep(0.05 * (attempt + 1))
    finally:
        temporary.unlink(missing_ok=True)


def run_turn(codex, directory, prompt, output, images, timeout, environment):
    """Start/resume a role thread, dispatch one task and wait for its completion event."""
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    role = "review" if output.name.startswith("review-") else "layout"
    session = output.parent / f"{role}-app-server-session.json"
    event_log = output.with_suffix(".jsonl")
    heartbeat = output.parent / f"{role}-heartbeat.json"
    messages = queue.Queue()
    process = subprocess.Popen([str(codex), "app-server", "--stdio"],
        cwd=directory, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
        stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace",
        bufsize=1, env=environment)

    def read_stdout():
        for line in process.stdout:
            try:
                messages.put(json.loads(line))
            except json.JSONDecodeError:
                messages.put({"method": "bridge/invalidJson", "raw": line[:500]})

    def read_stderr():
        with output.with_suffix(".stderr.log").open("w", encoding="utf-8") as stream:
            for line in process.stderr:
                stream.write(line)

    threading.Thread(target=read_stdout, daemon=True).start()
    threading.Thread(target=read_stderr, daemon=True).start()
    next_id = 0

    def send(method, params=None):
        nonlocal next_id
        next_id += 1
        process.stdin.write(json.dumps({"id": next_id, "method": method,
            "params": params or {}}, ensure_ascii=False) + "\n")
        process.stdin.flush()
        return next_id

    deadline = time.monotonic() + timeout
    try:
        with event_log.open("w", encoding="utf-8") as stream:
            def receive(expected_id=None):
                while time.monotonic() < deadline:
                    try:
                        event = messages.get(timeout=min(5, max(.1, deadline-time.monotonic())))
                    except queue.Empty:
                        if process.poll() is not None:
                            raise BridgeError(f"App Server exited {process.returncode}; see {event_log}")
                        _write_atomic(heartbeat, {"role": role, "thread_id": thread_id,
                            "time": time.time(), "state": "waiting"})
                        continue
                    stream.write(json.dumps(event, ensure_ascii=False) + "\n")
                    stream.flush()
                    _write_atomic(heartbeat, {"role": role, "thread_id": thread_id,
                        "time": time.time(), "state": event.get("method", "response")})
                    if "requestApproval" in str(event.get("method", "")):
                        raise BridgeError("App Server requested approval; bridge will not bypass it")
                    if expected_id is None or event.get("id") == expected_id:
                        return event
                raise BridgeError(f"App Server turn timed out; see {event_log}")

            thread_id = None
            init = send("initialize", {"clientInfo": {"name": "training_pcb_bridge",
                "title": "Training PCB controller", "version": "0.1.0"}, "capabilities": {}})
            response = receive(init)
            if "error" in response:
                raise BridgeError(f"App Server initialize failed: {response['error']}")
            process.stdin.write(json.dumps({"method": "initialized", "params": {}}) + "\n")
            process.stdin.flush()
            if session.exists():
                thread_id = json.loads(session.read_text(encoding="utf-8"))["thread_id"]
                request = send("thread/resume", {"threadId": thread_id,
                    "cwd": str(directory), "sandbox": "workspace-write"})
            else:
                request = send("thread/start", {"cwd": str(directory), "ephemeral": False,
                    "sandbox": "workspace-write", "approvalPolicy": "never"})
            response = receive(request)
            if "error" in response:
                raise BridgeError(f"App Server thread start/resume failed: {response['error']}")
            thread_id = response["result"]["thread"]["id"]
            _write_atomic(session, {"thread_id": thread_id, "role": role,
                "cwd": str(directory), "last_output": str(output), "updated": time.time()})
            inputs = [{"type": "text", "text": prompt}]
            inputs.extend({"type": "localImage", "path": str(path)} for path in images)
            request = send("turn/start", {"threadId": thread_id, "input": inputs})
            response = receive(request)
            if "error" in response:
                raise BridgeError(f"App Server turn start failed: {response['error']}")
            while True:
                event = receive()
                if event.get("method") != "turn/completed":
                    continue
                turn = event.get("params", {}).get("turn", {})
                if turn.get("status") != "completed":
                    raise BridgeError(f"App Server turn ended {turn.get('status')}: {turn.get('error')}")
                messages_out = [item.get("text", "") for item in turn.get("items", [])
                    if item.get("type") == "agentMessage"]
                if not messages_out:
                    raise BridgeError("App Server turn completed without an agent message")
                output.write_text(messages_out[-1], encoding="utf-8")
                _write_atomic(session, {"thread_id": thread_id, "role": role,
                    "cwd": str(directory), "last_output": str(output), "updated": time.time(),
                    "last_turn_id": turn.get("id")})
                return messages_out[-1]
    finally:
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
