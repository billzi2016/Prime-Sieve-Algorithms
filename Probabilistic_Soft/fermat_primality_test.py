"""费马素性检验。"""

from __future__ import annotations

import argparse
import math
import random


def _pick_bases(number: int, rounds: int, seed: int | None) -> list[int]:
    """为费马检验选择测试底数。

    这里默认随机选择，是因为费马检验本身就是典型的概率性测试。
    如果传入 seed，则结果可复现，便于教学和实验记录。
    """

    if number <= 4:
        return []

    rng = random.Random(seed)
    return [rng.randrange(2, number - 1) for _ in range(rounds)]


def is_probable_prime(number: int, rounds: int = 10, seed: int | None = None) -> bool:
    """使用费马小定理做概率性素性测试。

    判定逻辑：
    - 若 n 为素数，且 gcd(a, n) = 1，则应满足 a^(n-1) ≡ 1 (mod n)。
    - 若出现不满足，则一定是合数。
    - 若多轮都满足，只能说“可能是素数”，不能说“已经严格证明是素数”。
    """

    if number < 2:
        return False
    if number in (2, 3):
        return True
    if number % 2 == 0:
        return False

    for base in _pick_bases(number, rounds, seed):
        # 如果底数和 n 有公共因子，可以立刻断定 n 是合数。
        if math.gcd(base, number) != 1:
            return False

        # 费马同余一旦失败，结论是确定的：n 一定不是素数。
        if pow(base, number - 1, number) != 1:
            return False

    return True


def explain_limitation() -> str:
    """返回费马检验局限性的简述。"""

    return (
        "费马检验不能无条件保证正确。某些 Carmichael 数会让很多底数都通过测试，"
        "因此它适合做入门示例，不适合作为严格的最终判定依据。"
    )


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="运行费马素性检验。")
    parser.add_argument("--number", type=int, default=97, help="待判定整数。")
    parser.add_argument("--rounds", type=int, default=10, help="测试轮数。")
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="可选随机种子，便于复现实验。",
    )
    return parser


def main() -> None:
    args = _build_parser().parse_args()
    result = is_probable_prime(args.number, rounds=args.rounds, seed=args.seed)
    print(f"输入整数: {args.number}")
    print(f"测试轮数: {args.rounds}")
    print(f"费马检验结果: {'可能是素数' if result else '合数'}")
    print(f"说明: {explain_limitation()}")


if __name__ == "__main__":
    main()
