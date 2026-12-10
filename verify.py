#!/usr/bin/env python3
"""Standalone zero-dependency verifier for VerifyHash ZK-Hash Inverse S-Box & ZK Curve chains."""
import os, re, random

HERE = os.path.dirname(os.path.abspath(__file__))

CHAINS = [
    ("bn254_fr_inv5", "BN254 Fr x^(1/5) (Rescue-Prime/Anemoi/Griffin)", "bn254_fr_inv5_251s_44m.acc", 0x26b6a528b427b35493736af8679aad17535cb9d394945a0dcfe7f7a98ccccccd, 0x30644e72e131a029b85045b68181585d2833e84879b9709143e1f593f0000001, "root5"),
    ("bn254_fr_inv7", "BN254 Fr x^(1/7) (Rescue-Prime/Anemoi/Griffin)", "bn254_fr_inv7_250s_42m.acc", 0x1ba70841a540edceb2770343b7b7a0353b8b60296a20d29c26ca432ff6db6db7, 0x30644e72e131a029b85045b68181585d2833e84879b9709143e1f593f0000001, "root7"),
    ("bls381_fr_inv5", "BLS12-381 Fr x^(1/5) (Rescue-Prime/Anemoi/Griffin)", "bls381_fr_inv5_251s_40m.acc", 0x2e5f0fbadd72321ce14a56699d73f002217f0e679998f19933333332cccccccd, 0x73eda753299d7d483339d80809a1d80553bda402fffe5bfeffffffff00000001, "root5"),
    ("bls381_fr_inv7", "BLS12-381 Fr x^(1/7) (Rescue-Prime/Anemoi/Griffin)", "bls381_fr_inv7_249s_45m.acc", 0x31aefe915afa5a4383ab137128b3136fff51464a6db6276d49249248b6db6db7, 0x73eda753299d7d483339d80809a1d80553bda402fffe5bfeffffffff00000001, "root7"),
    ("pallas_fr_inv5", "Pallas Fr x^(1/5) (Pasta Rescue/Anemoi)", "pallas_fr_inv5_253s_26m.acc", 0x333333333333333333333333333333334e9ee0c9a10a60e2e0f0f3f0cccccccd, 0x40000000000000000000000000000000224698fc094cf91b992d30ed00000001, "root5"),
    ("vesta_fr_inv5", "Vesta Fr x^(1/5) (Pasta Rescue/Anemoi)", "vesta_fr_inv5_254s_26m.acc", 0x333333333333333333333333333333334e9ee0c9a143ba4ad69f2280cccccccd, 0x40000000000000000000000000000000224698fc0994a8dd8c46eb2100000001, "root5"),
    ("stark252_inv3", "Stark252 x^(1/3) (Cairo Rescue/Anemoi)", "stark252_inv3_250s_14m.acc", 0x555555555555560aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaab, 0x800000000000011000000000000000000000000000000000000000000000001, "root3"),
    ("stark252_inv", "Stark252 Fp inv (p - 2)", "stark252_inv_250s_12m.acc", 0x800000000000010ffffffffffffffffffffffffffffffffffffffffffffffff, 0x800000000000011000000000000000000000000000000000000000000000001, "inv"),
    ("secq256k1_sqrt", "Secq256k1 Fp sqrt (t - 1)/2 (Halo2/Nova)", "secq256k1_sqrt_248s_32m.acc", 0x1fffffffffffffffffffffffffffffffd755db9cd5e9140777fa4bd19a06c82, 0xfffffffffffffffffffffffffffffffebaaedce6af48a03bbfd25e8cd0364141, "sqrt_ts"),
]

def eval_acc(path):
    env = {"x": 1}
    S = M = 0
    ret = None
    with open(path) as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("//") or line.startswith("#"):
                continue
            if line.startswith("return "):
                ret = env[line.split()[1]]
                continue
            lhs, rhs = [p.strip() for p in line.split("=", 1)]
            if rhs.isdigit():
                env[lhs] = int(rhs)
            elif rhs.startswith("double("):
                env[lhs] = env[rhs[7:-1].strip()] * 2
                S += 1
            elif rhs.startswith("shift("):
                a, k = [p.strip() for p in rhs[6:-1].split(",")]
                k = int(k)
                env[lhs] = env[a] << k
                S += k
            elif rhs.startswith("add(shift("):
                m = re.match(r"add\(shift\((\w+),\s*(\d+)\),\s*(\w+)\)", rhs)
                k = int(m.group(2))
                env[lhs] = (env[m.group(1)] << k) + env[m.group(3)]
                S += k
                M += 1
            elif rhs.startswith("add("):
                a, b = [p.strip() for p in rhs[4:-1].split(",")]
                env[lhs] = env[a] + env[b]
                M += 1
            else:
                raise ValueError(f"Unrecognized instruction: {line}")
    return ret, S, M

def main():
    rng = random.Random(2026)
    for slug, label, acc_name, target, mod, kind in CHAINS:
        exp, S, M = eval_acc(os.path.join(HERE, acc_name))
        assert exp == target, f"{slug}: exponent mismatch"
        t_odd = mod - 1
        while t_odd % 2 == 0:
            t_odd //= 2
        for _ in range(100):
            x = rng.randrange(1, mod)
            y = pow(x, exp, mod)
            if kind == "root5":
                assert pow(y, 5, mod) == x
            elif kind == "root7":
                assert pow(y, 7, mod) == x
            elif kind == "root3":
                assert pow(y, 3, mod) == x
            elif kind == "inv":
                assert (y * x) % mod == 1
            elif kind == "sqrt_ts":
                assert (x * y * y) % mod == pow(x, t_odd, mod)
        print(f"[PASS] {slug:16s} | {S+M:3d} ops = {S:3d}S + {M:2d}M | 0.80={0.8*S+M:6.2f} | 0.92={0.92*S+M:6.2f} | 100/100")
    print(f"\nALL {len(CHAINS)}/{len(CHAINS)} CHAINS VERIFIED ({len(CHAINS)*100}/{len(CHAINS)*100} random field tests passed).")

if __name__ == "__main__":
    main()
