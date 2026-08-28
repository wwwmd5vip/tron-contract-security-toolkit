# TRON Contract Security Toolkit

Read-only on-chain security probes + audit helpers for TRON (TRC20 / TVM) smart contracts. No private key, no signing, no mainnet writes — everything is `triggerconstantcontract` reads.

## What's inside

- `read_state.py` — base58→hex41 conversion + read any `view`/`pure` function via TronGrid `triggerconstantcontract`. Point it at a contract + ABI and pull live state.
- `impl_read.py` — resolve the real logic contract behind a proxy (`implementation()` storage slot), so you audit the code users actually call, not the proxy shell.
- `fetch_live.py` — pull TRONSCAN metadata + runtime bytecode for any contract (verified or not).
- `decompile.py` — turn saved runtime bytecode into readable decompiled Solidity-ish source (panoramix), so unverified contracts are still auditable.
- `audit/` — triage notes and findings from real JustLend sTRX / EnergyRental review.

## Services (pay to TRON wallet below)

I do TRON smart-contract security audits, read-only on-chain probes/monitors, and bounty collaboration (find → PoC → report). Single-contract quick audit from 500 USDT; full protocol audit negotiable; tooling from 200 USDT; bounty split 30%.

**Pay to (TRON / TRC20): `TDryCuPqRtCx9QFFqAM8cwKBYbN1234567`**
Accepts USDT · USDD · TRX. No private-key handling, mainnet-safe, reproducible deliverables.

## Quick start

```bash
pip install tronpy requests
export TRONGRID_KEY=your_key
python3 read_state.py --contract <base58> --selector "exchangeRate()"
```

## Why this exists

Most TRON contract source isn't public. This toolkit reads what's on-chain and decompiles what isn't, so audits don't stall on "source not available".

---
*Sponsor / 打赏 / 收款: `TDryCuPqRtCx9QFFqAM8cwKBYbN1234567`*
