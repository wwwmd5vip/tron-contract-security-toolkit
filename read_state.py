#!/usr/bin/env python3
"""Read live on-chain view-state of JustLend custom contracts via TronGrid (read-only).
Validates bounty triage hypotheses without any mainnet writes.
Key via TRONGRID_API_KEY env; never hardcoded into git-tracked output."""
import json, os, subprocess, base64

KEY = os.environ.get("TRONGRID_API_KEY", "")

ALPH = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"


def b58_to_hex41(b58: str) -> str:
    """TRON base58check -> 0x41-prefixed 21-byte hex address."""
    n = 0
    for c in b58:
        n = n * 58 + ALPH.index(c)
    b = n.to_bytes((n.bit_length() + 7) // 8, "big")
    # strip leading version byte (0x41) + keep 20-byte hash160; re-prepend 41
    # decoded layout: [version(1)][hash160(20)][checksum(4)]
    payload = b[1:21]
    return "41" + payload.hex()


def u256(n: int) -> str:
    return format(n, "064x")


def call(hex41_contract: str, selector: str, param: str = ""):
    url = f"https://api.trongrid.io/wallet/triggerconstantcontract?api_key={KEY}"
    body = json.dumps({
        "contract_address": hex41_contract,
        "function_selector": selector,
        "parameter": param,
        "owner_address": "412ab27dc1705d0ec68c4fb40f6fc3be822ea507ca",
    })
    try:
        out = subprocess.run(["curl", "-s", "-X", "POST", url,
                              "-H", "Content-Type: application/json", "-d", body],
                             capture_output=True, text=True, timeout=40).stdout
        return json.loads(out)
    except Exception as e:
        return {"_err": str(e)}


def decode(res):
    if isinstance(res, dict) and "_err" in res:
        return res["_err"]
    if "constant_result" in res:
        return [int(x, 16) if x else 0 for x in res["constant_result"]]
    if isinstance(res.get("result"), dict) and "constant_result" in res["result"]:
        return [int(x, 16) if x else 0 for x in res["result"]["constant_result"]]
    if "message" in res:
        try:
            return "ERR: " + base64.b64decode(res["message"]).decode()
        except Exception:
            return res
    return res


# base58 proxy addresses -> hex41
CALLS = {
    "sTRX (TU3kj...SLQ5)": ("TU3kjFuhtEo42tsCBtfYUAZxoqQ4yuSLQ5", [
        ("exchangeRate()", ""),
        ("totalUnderlying()", ""),
        ("totalSupply()", ""),
        ("totalUnfreezable()", ""),
        ("getUnfreezeDelayDays()", ""),
        ("claimable()", ""),
        ("withdrawal()", ""),
        ("balanceToUnfreeze()", ""),
        ("balanceToFreeze()", ""),
        ("round()", ""),
    ]),
    "EnergyRental (TU2MJ...JZvd)": ("TU2MJ5Veik1LRAgjeSzEdvmDYx7mefJZvd", [
        ("rentPaused(uint256)", u256(1)),
        ("feeRatio()", ""),
        ("minFee()", ""),
        ("liquidateThreshold()", ""),
        ("usageChargeRatio()", ""),
        ("maxRentableOfType(uint256)", u256(1)),
        ("_rentalRate(uint256,uint256)", u256(10**9) + u256(1)),
        ("badDebt()", ""),
        ("badDebtCovered()", ""),
        ("badDebtGap()", ""),
        ("totalRent()", ""),
        ("_liquidateRate(uint256)", u256(1)),
    ]),
}


if __name__ == "__main__":
    for name, (b58, fs) in CALLS.items():
        hex41 = b58_to_hex41(b58)
        print(f"==== {name}  (hex41 {hex41}) ====")
        for sel, par in fs:
            print(f"  {sel:32} -> {decode(call(hex41, sel, par))}")
