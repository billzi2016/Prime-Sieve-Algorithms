"""Miller-Rabin 标准概率版实现。"""

from __future__ import annotations

import argparse
import random


def decompose_n_minus_one(number: int) -> tuple[int, int]:
    """将 n - 1 分解为 d * 2^s，其中 d 为奇数。"""

    s = 0
    d = number - 1
    while d % 2 == 0:
        d //= 2
        s += 1
    return s, d


def is_strong_probable_prime_base(number: int, base: int, s: int, d: int) -> bool:
    """判断 number 是否通过某个底数下的强伪素数测试。"""

    x = pow(base, d, number)
    if x in (1, number - 1):
        return True

    for _ in range(s - 1):
        x = pow(x, 2, number)
        if x == number - 1:
            return True

    return False


def _pick_bases(number: int, rounds: int, seed: int | None) -> list[int]:
    """随机选择 Miller-Rabin 测试底数。"""

    if number <= 4:
        return []
    rng = random.Random(seed)
    return [rng.randrange(2, number - 1) for _ in range(rounds)]


def is_probable_prime(number: int, rounds: int = 10, seed: int | None = None) -> bool:
    """标准 Miller-Rabin 概率性素性测试。

    关键点：
    - 如果某一轮发现矛盾，n 一定是合数。
    - 如果所有轮都通过，只能说 n 以极高概率是素数。
    - 随着 rounds 增大，误判概率会快速下降。
    """

    if number < 2:
        return False

    # 先快速处理一批小数和明显偶数。
    small_primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29)
    if number in small_primes:
        return True
    if number % 2 == 0:
        return False
    for prime in small_primes[1:]:
        if number % prime == 0:
            return False

    s, d = decompose_n_minus_one(number)

    for base in _pick_bases(number, rounds, seed):
        # 把底数压回模 n 的范围内，避免无意义的大底数。
        reduced_base = base % number
        if reduced_base in (0, 1):
            continue

        if not is_strong_probable_prime_base(number, reduced_base, s, d):
            return False

    return True


def explain_probability() -> str:
    """返回对概率性质的简短说明。"""

    return (
        "Miller-Rabin 比费马检验更可靠，但标准版本仍然属于概率算法。"
        "通过增加测试轮数，可以把误判概率压到极低。"
    )


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="运行 Miller-Rabin 概率版。")
    parser.add_argument("--number", type=int, default=97, help="待判定整数。")
    parser.add_argument("--rounds", type=int, default=10, help="测试轮数。")
    parser.add_argument("--seed", type=int, default=None, help="可选随机种子。")
    return parser


def main() -> None:
    args = _build_parser().parse_args()
    result = is_probable_prime(args.number, rounds=args.rounds, seed=args.seed)
    print(f"输入整数: {args.number}")
    print(f"测试轮数: {args.rounds}")
    print(f"Miller-Rabin 概率版结果: {'可能是素数' if result else '合数'}")
    print(f"说明: {explain_probability()}")


if __name__ == "__main__":
    main()
