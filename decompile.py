#!/usr/bin/env python3
"""Decompile saved TRON runtime bytecode into readable pseudo-Solidity.

Usage:
    python3 decompile.py live/sTRX_logic.bytecode.hex
    python3 decompile.py live/Market_logic.bytecode.hex

Uses panoramix (pip install panoramix-decompiler). TVM is EVM-compatible;
TRON precompile calls (freezebalancev2, delegateResource, ...) show up as
CALLs to fixed addresses and are annotated in the output.
"""
import sys, subprocess, os

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    path = sys.argv[1]
    code = open(path).read().strip()
    if not code.startswith("0x"):
        code = "0x" + code
    try:
        from panoramix import decompile_code
    except Exception as e:
        print("panoramix not installed. Run: pip install panoramix-decompiler")
        print("error:", e)
        return
    out = decompile_code(code)
    text = str(out)
    print(text)
    out_path = path + ".decompiled.sol"
    open(out_path, "w").write(text)
    print("\n[saved]", out_path)

if __name__ == "__main__":
    main()
