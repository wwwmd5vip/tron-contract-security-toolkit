import base58, json, urllib.request, sys

KEY = "6fa94d12-cc89-4c76-b7ea-a0c2df0af577"
ALPH = b"123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"

def dec(s):
    s = s.encode() if isinstance(s, str) else s
    z = 0
    for c in s:
        if c == ALPH[0]:
            z += 1
        else:
            break
    n = 0
    for c in s:
        n = n * 58 + ALPH.index(c)
    raw = n.to_bytes((n.bit_length() + 7) // 8 or 1, "big")
    return b"\x00" * z + raw

def hx(a):
    raw = dec(a)
    return "41" + raw[1:21].hex()

def to_b58(hex41):
    payload = bytes.fromhex(hex41[2:])
    n = int.from_bytes(payload, "big")
    s = ""
    while n > 0:
        s = ALPH[n % 58 : n % 58 + 1].decode() + s
        n //= 58
    return "1" * (20 - len(s)) + s

def call_impl(addr):
    HEX = hx(addr)
    body = json.dumps({"contract_address": HEX, "function_selector": "implementation()",
                       "parameter": "", "owner_address": HEX}).encode()
    req = urllib.request.Request(
        "https://api.trongrid.io/wallet/triggerconstantcontract?api_key=" + KEY,
        data=body, headers={"Content-Type": "application/json"})
    try:
        d = json.load(urllib.request.urlopen(req, timeout=25))
    except Exception as e:
        return addr, "ERR " + str(e)
    cr = d.get("constant_result") or []
    if not cr:
        return addr, "no-result " + str(d.get("Error", ""))
    h = bytearray.fromhex(cr[0])
    hex41 = "41" + bytes(h[12:]).hex()
    return addr, hex41 + "  (" + to_b58(hex41) + ")"

for a in ["TSe1pcCnU1tLdg69JvbFmQirjKwTbxbPrG",
          "TNoHbPuBQrVanVf9qxUsSvHdB2eDkeDAKD",
          "TU2MJ5Veik1LRAgjeSzEdvmDYx7mefJZvd",
          "TU3kjFuhtEo42tsCBtfYUAZxoqQ4yuSLQ5"]:
    print(a, "->", call_impl(a))
