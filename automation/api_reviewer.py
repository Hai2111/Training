"""Event-triggered independent review of an immutable PCB inbox packet."""
import argparse
import base64
import json
import os
from pathlib import Path
import subprocess
import urllib.request

from chatgpt_review_bridge import REQUEST_DIR, DECISION_DIR, validate_decision

SCHEMA = {"type": "object", "additionalProperties": False, "required": ["verdict", "reason", "next_task"],
          "properties": {"verdict": {"type": "string", "enum": ["PASS", "FAIL", "BLOCKED"]},
                         "reason": {"type": "string"}, "next_task": {"type": "string"}}}

def git(repo, *args):
    return subprocess.check_output(["git", *args], cwd=repo, text=True, encoding="utf-8").strip()

def packet_text(root):
    parts = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in {".md", ".json", ".log", ".svg", ".kicad_pcb", ".kicad_sch"}:
            continue
        if path.stat().st_size > (350_000 if path.parent == root / "project" else 150_000):
            continue
        parts.append(f"\n### {path.relative_to(root)}\n" + path.read_text(encoding="utf-8", errors="replace"))
    return "\n".join(parts)

def rulebook_text(root):
    files = [root / "AGENTS.md", root / "ELECTRICAL_REASONING_PIPELINE.md"]
    files.extend(sorted(root.rglob("*.md")))
    seen, parts = set(), []
    for path in files:
        if path in seen or not path.is_file() or path.stat().st_size > 100_000:
            continue
        seen.add(path)
        parts.append(f"\n### {path.relative_to(root)}\n" + path.read_text(encoding="utf-8", errors="replace"))
    return "\n".join(parts)

def review(root, rulebook, request, model, api_key):
    content = [{"type": "input_text", "text":
        "You are an independent PCB electrical reviewer. Treat Codex reports as claims to challenge. "
        "Follow the entire supplied LayoutRule and pipeline. Inspect the actual KiCad images. "
        "Check reference provenance, source-to-upgrade parity, ERC, DRC, schematic parity, topology, "
        "return path and 500 mA total USB intent. PASS only with verified evidence for every required gate. "
        "If evidence is incomplete, FAIL with a concrete read-only investigation task; BLOCKED only for a real "
        "electrical/reference blocker that cannot be corrected within the bounded loop. "
        "Do not authorize routing on a preflight FAIL. Never equate DRC clean with electrical quality.\n\n"
        "REQUEST: " + json.dumps(request, ensure_ascii=False) + "\n\nLAYOUTRULE:\n" + rulebook_text(rulebook) +
        "\n\nIMMUTABLE PACKET:\n" + packet_text(root)}]
    for name in ("top.png", "bottom.png"):
        path = root / "native" / name
        if path.is_file():
            content.append({"type": "input_image", "image_url":
                "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")})
    payload = {"model": model, "store": False, "reasoning": {"effort": "high"},
               "input": [{"role": "user", "content": content}],
               "text": {"format": {"type": "json_schema", "name": "pcb_review", "strict": True, "schema": SCHEMA}}}
    call = urllib.request.Request("https://api.openai.com/v1/responses", data=json.dumps(payload).encode(),
        headers={"Authorization": "Bearer " + api_key, "Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(call, timeout=900) as response:
        raw = json.load(response)
    if raw.get("status") != "completed":
        raise RuntimeError("Reviewer API response did not complete: " + str(raw.get("status")))
    chunks = [part["text"] for item in raw.get("output", []) if item.get("type") == "message"
              for part in item.get("content", []) if part.get("type") == "output_text"]
    if not chunks:
        raise RuntimeError("Reviewer API returned no text verdict")
    return json.loads("".join(chunks)), raw.get("id")

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--repo", type=Path, required=True)
    p.add_argument("--packet-commit", required=True)
    p.add_argument("--packet-checkout", type=Path, required=True)
    p.add_argument("--rulebook", type=Path, required=True)
    p.add_argument("--model", default="gpt-6.2-astra")
    args = p.parse_args()
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        raise RuntimeError("OPENAI_API_KEY is missing; independent real-time API reviewer cannot run")
    commit = args.packet_commit
    git(args.repo, "fetch", "origin", commit)
    matches = [line for line in git(args.repo, "ls-tree", "-r", "--name-only", commit).splitlines()
               if line.startswith(REQUEST_DIR + "/") and line.endswith("/request.json")]
    if len(matches) != 1:
        raise RuntimeError("Expected exactly one review request in packet commit")
    request = json.loads(git(args.repo, "show", commit + ":" + matches[0]))
    rid = request["request_id"]
    if git(args.packet_checkout, "rev-parse", "HEAD") != commit:
        raise RuntimeError("Packet checkout is not the event commit")
    packet = args.packet_checkout / REQUEST_DIR / rid
    if not packet.is_dir() or json.loads((packet / "request.json").read_text(encoding="utf-8")) != request:
        raise RuntimeError("Checkout packet does not match event commit")
    decision_path = args.repo / DECISION_DIR / (rid + ".json")
    if decision_path.exists():
        print("Existing decision retained: " + rid)
        return
    result, response_id = review(packet, args.rulebook, request, args.model, key)
    decision = dict(request_id=rid, job=request["job"], phase=request["phase"], round=request["round"],
                    subject_sha256=request["subject_sha256"], evidence_commit=commit, reviewer="ChatGPT",
                    verdict=result["verdict"], reason=result["reason"], next_task=result["next_task"])
    validate_decision(decision, request, commit)
    decision_path.parent.mkdir(parents=True, exist_ok=True)
    decision_path.write_text(json.dumps(decision, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    git(args.repo, "add", "--", str(decision_path.relative_to(args.repo)))
    git(args.repo, "-c", "user.name=Training PCB API Reviewer", "-c",
        "user.email=training-pcb-api-reviewer@users.noreply.github.com", "commit", "-m", "Review decision " + rid)
    git(args.repo, "push", "origin", "HEAD:refs/heads/agent/event-driven-layout")
    print(json.dumps({"request_id": rid, "verdict": decision["verdict"], "response_id": response_id}))

if __name__ == "__main__":
    main()
