# STRXG1 (sTRX staking) — Manual Audit

- Source: pasted by WREN (deployed at proxy `TU3kjFuhtEo42tsCBtfYUAZxoqQ4yuSLQ5` → impl `TSe1pcCnU1tLdg69JvbFmQirjKwTbxbPrG` = STRXG1).
- STRXG1 is itself `is_proxy:true` → delegates to `T9yD14Nj9j7xAB4dbGeiX9h8unkKHxuWwb` (unverified on TRONSCAN) for 6 custom funcs: `expireUnfreezeBalanceV2`, `withdrawexpireunfreeze`, `rewardBalance`, `withdrawreward`, `totalVoteCount`, `vote`. All freeze/unfreeze primitives (`freezebalancev2`, `unfreezebalancev2`, `delegateResource`, `unDelegateResource`, `totalDelegatedResource`, `unfreezableBalanceV2`, `availableUnfreezeV2Size`) are TRON TVM builtins. `chain.unfreezeDelayDays` is a TRON global.
- Pragma `^0.8.18` → no arithmetic overflow; checks-effects-interactions is mostly respected.
- Cross-check vs on-chain (read 2026-08-28): `claimable()≈5.36M TRX`, `withdrawal()≈33.5M TRX` match the `x_ = x + 1` encoding (`claimable()` returns `claimable_ - 1`). `exchangeRate≈1.313e18` matches `totalUnderlying*1e30/totalSupply`. Source ⇄ deployed semantics consistent.

## Findings

### F1 — Reentrancy surface in `_updateIndex` (via `receive()`) — Low / needs Market source to confirm
`_deposit` (called by `deposit()`, `init()`, and `receive()`/`fallback()`) carries the `_updateIndex` modifier, which makes an **external** call `market.claimRental()` in the leading part and `market.updateRentRate()` in the trailing part.
- If `claimRental()` pays STRXG1 via a plain TRX transfer (hitting `receive()` → `_deposit` → re-enter `_updateIndex` → `claimRental()` again), this recurses and mints sTRX to `msg.sender` (= the Market contract) each hop.
- Intended sink is `receiveRental(){value:}()` (`onlyMarket`, no callback). If the Market uses `receiveRental`, the path is NOT reentrant. **Confirm with Market source.** Not user-exploitable (Market is trusted/admin).

### F2 — `view*` functions named "view" but mutate (Low)
`viewBalanceStructure()`, `viewAssetsStructure()`, `balanceOfUnderlying(address)` are declared `external` and carry `_updateIndex`, which calls `market.claimRental()` / `market.updateRentRate()` (state-changing, gas-spending). They will revert under `eth_call`/static view and cost gas on-chain. Likely should be pure view or drop the modifier. Front-ends relying on them break.

### F3 — `receive()`/`fallback()` treat any inbound TRX as a deposit (Info)
Anyone sending TRX to the contract mints sTRX 1:1. By-design for a staking pool, but note: erroneous transfers are silently "staked". No loss to other users.

### F4 — Expiry/claimable interaction could double-count (HIGH if T9yD14 mis-impl) — BLOCKED on T9yD14
`claim()`/`claimAll()`:
```
if (address(this).expireUnfreezeBalanceV2(curTimestamp) > 0) {
    setClaimable(claimable() + withdrawexpireunfreeze());
}
```
If `expireUnfreezeBalanceV2` returns the expired amount WITHOUT clearing it, and `withdrawexpireunfreeze()` also returns it WITHOUT clearing, calling `claim()` twice would add the expired amount to `claimable` twice → user could drain more than entitled. Verify T9yD14 clears state exactly once. **Needs T9yD14 G1 logic source.**

### F5 — Withdrawable bounded by `totalUnfreezable()` (design risk, Low)
`withdraw`/`withdrawExact` require `withdrawAmount + balanceToUnfreeze() <= totalUnfreezable()`. If frozen-for-energy (via `marketDelegateResource` to SRs chosen in `voteSrs`) is large, `totalUnfreezable()` shrinks and user withdrawals can fail until undelegate. Inherent liquid-staking risk; document, not a bug.

### F6 — Admin centralization (Info)
`onlyAdmin`: `setReserveFactors`, `setReserveAdmin`, `setMaxAmountForEnergy`, `init`, `_become` (upgrade brains). `onlyReserveAdmin`: `claimReserves`, `reservePayBadDebt` (drains reserves / pays bad debt). `onlyVoteOperator`: `voteSrs`, `setMinFreezeAmount`. Standard for this protocol; note as centralization.

## Not a bug (verified)
- `claim()`/`claimAll()` use CEI: `round`/`underlyingToClaim` zeroed and `claimIndex` advanced BEFORE `_doTransferOut` (`.transfer`, gas-limited). No reentrancy theft.
- `withdrawInternal`/`withdrawExactInternal` rounding favours the contract (rounds down user TRX / up burned sTRX); bounded, no drain.
- `claimable`/`withdrawal` `+1`/`-1` encoding is internally consistent.

## Verdict on STRXG1 alone
No user-exploitable HIGH found in STRXG1 itself. The real surface is in the **Market/EnergyRental** contract (`marketDelegateResource`, `marketUndelegateResource`, `claimRental`, `repayBadDebt`, `rentResource` amount/`msg.value`) and the **T9yD14 G1 logic** (F4). Those sources are NOT on public GitHub — need WREN to paste them (matching `TU2MJ5Veik1LRAgjeSzEdvmDYx7mefJZvd` / MarketG1 and the T9yD14 impl).
