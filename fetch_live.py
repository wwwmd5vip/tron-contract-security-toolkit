import base58, json, subprocess, os, hashlib

KEY = "6fa94d12-cc89-4c76-b7ea-a0c2df0af577"

def hx(a):
    raw = base58.b58decode(a)
    return "41" + raw[1:21].hex()

def b58check(hex41):
    payload = bytes.fromhex(hex41)
    chk = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    return base58.b58encode(payload + chk).decode()

# self-test
assert b58check(hx("TU3kjFuhtEo42tsCBtfYUAZxoqQ4yuSLQ5")) == "TU3kjFuhtEo42tsCBtfYUAZxoqQ4yuSLQ5", "encoder broken"
print("encoder self-test OK")

def tronscan(addr):
    out = subprocess.run(["curl", "-s", "-m", "25",
                          "https://apilist.tronscan.org/api/contract?contract=" + addr,
                          "-H", "User-Agent: Mozilla/5.0"],
                         capture_output=True, text=True).stdout
    try:
        d = json.loads(out)
        data = (d.get("data") or [])
        return data[0] if data else {}
    except Exception:
        return {}

def getcontractinfo(hex41):
    body = json.dumps({"value": hex41}).encode()
    out = subprocess.run(["curl", "-s", "-m", "30", "-X", "POST",
                          "https://api.trongrid.io/wallet/getcontractinfo?api_key=" + KEY,
                          "-H", "Content-Type: application/json", "-d", body],
                         capture_output=True, text=True).stdout
    try:
        return json.loads(out)
    except Exception:
        return {}

os.makedirs("bounty/justlend/live", exist_ok=True)
live = {
    "sTRX_logic":   "41c79446659d2fabc1f6c3069902c606ce202b7c5b",
    "Market_logic": "418cb94f0ccb41cc8de909e00b01edef6a717ade8c",
}
for name, hex41 in live.items():
    b58 = b58check(hex41)
    print("=" * 60)
    print(name, b58, hex41)
    meta = tronscan(b58)
    print("  name:", meta.get("name"))
    print("  verify_status:", meta.get("verify_status"))
    print("  is_proxy:", meta.get("is_proxy"), "proxy_impl:", meta.get("proxy_implementation"))
    print("  ALL KEYS:", list(meta.keys()))
    mm = meta.get("methodMap") or {}
    if mm:
        print("  methodMap func count:", len(mm))
        print("  methodMap sample:", list(mm.keys())[:15])
    json.dump(meta, open("bounty/justlend/live/" + name + ".meta.json", "w"), indent=1)
    info = getcontractinfo(hex41)
    bc = info.get("bytecode") or info.get("runtimecode") or ""
    abi = info.get("abi")
    print("  getcontractinfo keys:", list(info.keys()))
    print("  bytecode len:", len(bc) if isinstance(bc, str) else "n/a")
    if bc:
        open("bounty/justlend/live/" + name + ".bytecode.hex", "w").write(bc if isinstance(bc, str) else "")
    if abi:
        json.dump(abi, open("bounty/justlend/live/" + name + ".abi.json", "w"), indent=1)
    print("  saved.")
