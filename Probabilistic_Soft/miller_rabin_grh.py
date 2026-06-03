"""基于 GRH 理论上界思路的 Miller-Rabin 版本。

说明：
- 本文件展示的是“在广义黎曼猜想等理论前提下，测试有限基集合即可覆盖”的思想。
- 它的重点是理论展示，而不是大规模工程优化。
- 这里的“确定性”是条件性的，应与 AKS 的无条件确定性区分开。
"""

from __future__ import annotations

import argparse
import math


def decompose_n_minus_one(number: int) -> tuple[int, int]:
    s = 0
    d = number - 1
    while d % 2 == 0:
        d //= 2
        s += 1
    return s, d


def is_strong_probable_prime_base(number: int, base: int, s: int, d: int) -> bool:
    x = pow(base, d, number)
    if x in (1, number - 1):
        return True
    for _ in range(s - 1):
        x = pow(x, 2, number)
        if x == number - 1:
            return True
    return False


def grh_witness_bound(number: int) -> int:
    """给出基于 GRH 思路的见证底数上界。

    常见理论表达之一是：
    - 若 n 为合数，则存在 a < 2 * (ln n)^2 能揭穿它。

    这里直接把这个上界写成可执行函数，便于教学展示。
    """

    if number < 3:
        return 2
    return max(2, math.floor(2 * (math.log(number) ** 2)))


def generate_bases(number: int) -> list[int]:
    """生成需要检查的固定基集合。"""

    upper_bound = min(number - 2, grh_witness_bound(number))
    if upper_bound < 2:
        return []
    return list(range(2, upper_bound + 1))


def is_prime_under_grh(number: int) -> bool:
    """在 GRH 前提解释下的 Miller-Rabin 固定基版本。"""

    if number < 2:
        return False

    small_primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29)
    if number in small_primes:
        return True
    if number % 2 == 0:
        return False
    for prime in small_primes[1:]:
        if number % prime == 0:
            return False

    s, d = decompose_n_minus_one(number)

    for base in generate_bases(number):
        if not is_strong_probable_prime_base(number, base, s, d):
            return False

    return True


def explain_theory() -> str:
    """返回对该版本理论定位的说明。"""

    return (
        "该版本演示的是：在 GRH 等理论前提下，只测试有限基集合即可覆盖全部反例。"
        "因此它体现的是条件性确定性，而不是 AKS 那种无条件确定性。"
    )


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="运行 Miller-Rabin 的 GRH 展示版。")
    parser.add_argument("--number", type=int, default=97, help="待判定整数。")
    return parser


def main() -> None:
    args = _build_parser().parse_args()
    bases = generate_bases(args.number)
    result = is_prime_under_grh(args.number)
    print(f"输入整数: {args.number}")
    print(f"固定基个数: {len(bases)}")
    print(f"固定基范围: {bases[:10]}{' ...' if len(bases) > 10 else ''}")
    print(f"GRH 版判定结果: {'素数' if result else '合数'}")
    print(f"说明: {explain_theory()}")


if __name__ == "__main__":
    main()
