#!/usr/bin/env python3
"""Populate placement-only candidate folders with source project companion files.

Non-destructive: only creates missing companion files. NEVER alters a .kicad_pcb.
Run from anywhere after cloning the experimental branch.
"""
from pathlib import Path
import hashlib
import shutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SOURCE = ROOT / "stm8_rgb_usb_c_v2"
TRIALS = (HERE / "T01_Q2_locked", HERE / "T02_RGB_grouped")
COMPANIONS = ("stm8_rgb_usb_c_v2.kicad_sch", "stm8_rgb_usb_c_v2.kicad_pro",
              "stm8_local.kicad_sym", "sym-lib-table", "fp-lib-table")

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    for trial in TRIALS:
        pcb = trial / "stm8_rgb_usb_c_v2.kicad_pcb"
        if not pcb.is_file():
            raise SystemExit(f"Missing candidate PCB: {pcb}")
        print(f"\n{trial.name}: placement-only board = {digest(pcb)}")
        for fname in COMPANIONS:
            src, dst = SOURCE / fname, trial / fname
            if not src.is_file():
                if fname == "fp-lib-table":
                    continue
                raise SystemExit(f"Missing source file: {src}")
            if dst.exists():
                if digest(src) != digest(dst):
                    raise SystemExit(f"Refusing overwrite of owner-modified file: {dst}")
                print("  verified existing:", fname)
            else:
                shutil.copy2(src, dst)
                print("  copied:", fname)
    print("\nReady for manual KiCad placement/courtyard inspection.")
    print("NO routing, DRC, ERC or schematic-parity pass has been claimed.")

if __name__ == "__main__":
    main()
