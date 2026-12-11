# ZK-Hash Inverse S-Boxes, Stark252 Inversion and secq256k1 Square Root — Constant-Time Addition Chains

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25074435.svg)](https://doi.org/10.5281/zenodo.25074435)

Author: **VerifyHash** (<https://verifyhash.com>)  
Date: 2026

Nine verified constant-time addition chains:

- **Inverse power maps** $x^{1/\alpha} = x^{\alpha^{-1} \bmod (q-1)}$ for $\alpha = 5, 7$ over BN254 Fr and BLS12-381 Fr, $\alpha = 5$ over both Pasta fields, and $\alpha = 3$ over the Stark252 field ($p = 2^{251} + 17 \cdot 2^{192} + 1$). These are the inverse S-boxes evaluated by arithmetization-oriented hashes that use $x^{1/\alpha}$ (Rescue-Prime, Anemoi, Griffin-style designs) when computed natively, outside a circuit.
- **Stark252 field inversion** $x^{p-2}$.
- **secq256k1 base-field square root**, Tonelli–Shanks exponent $(t-1)/2$ (the secq256k1 base field is the secp256k1 group order).

## Results

Operation counts as `S + M` (squarings + multiplications), with `0.8 S + M` in brackets. Baseline: [mmcloughlin/addchain](https://github.com/mmcloughlin/addchain) v0.4.0 run on the same exponent.

| Field | Map | Exponent | This chain | addchain v0.4.0 | Binary | vs addchain | File |
|---|---|---|---:|---:|---:|---|---|
| BN254 Fr | `x^(1/5)` | 5⁻¹ mod (r−1) | **295 = 251 S + 44 M** (244.80) | 307 = 249 S + 58 M (257.20) | 388 = 253 S + 135 M | cheaper while S/M < 7 | `bn254_fr_inv5_251s_44m.acc` |
| BN254 Fr | `x^(1/7)` | 7⁻¹ mod (r−1) | **292 = 250 S + 42 M** (242.00) | 301 = 247 S + 54 M (251.60) | 377 = 252 S + 125 M | cheaper while S/M < 4 | `bn254_fr_inv7_250s_42m.acc` |
| BLS12-381 Fr | `x^(1/5)` | 5⁻¹ mod (r−1) | **291 = 251 S + 40 M** (240.80) | 305 = 250 S + 55 M (255.00) | 382 = 253 S + 129 M | cheaper while S/M < 15 | `bls381_fr_inv5_251s_40m.acc` |
| BLS12-381 Fr | `x^(1/7)` | 7⁻¹ mod (r−1) | **294 = 249 S + 45 M** (244.20) | 305 = 247 S + 58 M (255.60) | 386 = 253 S + 133 M | cheaper while S/M < 6.5 | `bls381_fr_inv7_249s_45m.acc` |
| Pallas Fp (= Vesta Fr) | `x^(1/5)` | 5⁻¹ mod (p−1) | **279 = 253 S + 26 M** (228.40) | 290 = 245 S + 45 M (241.00) | 377 = 253 S + 124 M | cheaper while S/M < 2.38 | `pallas_fr_inv5_253s_26m.acc` |
| Vesta Fp (= Pallas Fr) | `x^(1/5)` | 5⁻¹ mod (q−1) | **280 = 254 S + 26 M** (229.20) | 290 = 245 S + 45 M (241.00) | 377 = 253 S + 124 M | cheaper while S/M < 2.11 | `vesta_fr_inv5_254s_26m.acc` |
| Stark252 Fp | `x^(1/3)` | 3⁻¹ mod (p−1) | **264 = 250 S + 14 M** (214.00) | 266 = 248 S + 18 M (216.40) | 374 = 250 S + 124 M | cheaper while S/M < 2 | `stark252_inv3_250s_14m.acc` |
| Stark252 Fp | inversion | p − 2 | **262 = 250 S + 12 M** (212.00) | 269 = 244 S + 25 M (220.20) | 444 = 251 S + 193 M | cheaper while S/M < 2.17 | `stark252_inv_250s_12m.acc` |
| secq256k1 Fp | square root (Tonelli–Shanks) | (t − 1)/2 | **280 = 248 S + 32 M** (230.40) | 285 = 246 S + 39 M (235.80) | 437 = 248 S + 189 M | cheaper while S/M < 3.5 | `secq256k1_sqrt_248s_32m.acc` |

Every chain is shorter than addchain's (2 to 14 operations). Since 10 December 2026 all nine are listed at [additionchains.com](https://additionchains.com/LargeChains.html). None of the lengths is proved optimal.

### Shorter chains since published

On 10 December 2026, [additionchains.com](https://additionchains.com/LargeChains.html#seven-shorter-chains) (Neill Clift, with his Crouton search program and Codex) listed shorter chains for seven of these exponents: BLS12-381 Fr `x^(1/5)` `277 = 245 S + 32 M`, BLS12-381 Fr `x^(1/7)` `282 = 247 S + 35 M`, Pallas Fp `x^(1/5)` `276 = 250 S + 26 M`, Vesta Fp `x^(1/5)` `276 = 251 S + 25 M`, Stark252 `x^(1/3)` `261 = 250 S + 11 M`, Stark252 inversion `261 = 250 S + 11 M`, and the secq256k1 square-root helper `275 = 245 S + 30 M` (which reuses the first 271 steps of our [secp256k1 scalar-inversion chain](https://github.com/verifyhash/secp256k1-scalar-inv-282)). We checked all seven against the exponents in `verify.py`, and they pass. The chains in this repository are listed there as the earlier VerifyHash entries. The two BN254 Fr chains here are the ones listed.

**Pasta naming.** Pallas has base field Fp and scalar field Fq; Vesta has them the other way round. `pallas_fr_inv5_*` works in **Pallas Fp** (= Vesta's scalar field) and `vesta_fr_inv5_*` works in **Vesta Fp** (= Pallas Fq). The file names are kept as first published; the exponents are checked by `verify.py`.

## Files

- `*.acc` — each chain in addchain-style notation
- `*_steps.txt` — each chain as an explicit step list (`v[k] = v[i] + v[j]`)
- `verify.py` — zero-dependency Python 3 verifier

## Verification

```bash
python3 verify.py
```

Rebuilds every chain from 1, checks the exact exponent and the `S`/`M` counts, and checks 100 random field elements per chain (900 in total).

## Cite

VerifyHash (2026). *Constant-time addition chains for ZK-hash inverse S-boxes (x^(1/5), x^(1/7), x^(1/3)) and Stark252 / secq256k1 inversion and square root.* Zenodo. <https://doi.org/10.5281/zenodo.25074435>

## License

MIT — Copyright (c) 2026 VerifyHash (https://verifyhash.com).
