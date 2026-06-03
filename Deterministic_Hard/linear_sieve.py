"""欧拉筛（线性筛）实现。"""

from __future__ import annotations

import argparse


def linear_sieve(limit: int) -> tuple[list[int], list[int]]:
    """返回素数列表与最小质因子表。

    欧拉筛与传统埃氏筛的核心区别在于：
    - 它保证每个合数只被“最小质因子”筛掉一次。
    - 因而在理论上具有严格 O(N) 的时间复杂度。

    返回值说明：
    - primes: 不大于 limit 的全部素数
    - smallest_prime_factor: 对每个整数记录其最小质因子
    """

    if limit < 2:
        return [], [0] * (limit + 1)

    primes: list[int] = []
    smallest_prime_factor = [0] * (limit + 1)

    for value in range(2, limit + 1):
        # 如果当前数还没有被标记过，说明它本身就是素数。
        if smallest_prime_factor[value] == 0:
            smallest_prime_factor[value] = value
            primes.append(value)

        for prime in primes:
            composite = value * prime
            if composite > limit:
                break

            smallest_prime_factor[composite] = prime

            # 一旦 prime 超过 value 的最小质因子，就必须停止。
            # 这样才能保证 composite 只在“最小质因子”这一条路径上被处理一次。
            if prime == smallest_prime_factor[value]:
                break

    return primes, smallest_prime_factor


def generate_primes(limit: int) -> list[int]:
    """返回不大于 limit 的全部素数。"""

    primes, _ = linear_sieve(limit)
    return primes


def factorize_with_spf(number: int, smallest_prime_factor: list[int]) -> list[int]:
    """借助最小质因子表分解整数。

    这个辅助函数不是线性筛主流程必需品，但能体现：
    - 线性筛除了“筛素数”，还顺手提供了大量数论信息。
    """

    if number < 2:
        return []

    factors: list[int] = []
    current = number
    while current > 1:
        factor = smallest_prime_factor[current]
        factors.append(factor)
        current //= factor
    return factors


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="运行欧拉筛。")
    parser.add_argument("--limit", type=int, default=100, help="筛选上界，默认 100。")
    parser.add_argument(
        "--factorize",
        type=int,
        default=None,
        help="可选：使用最小质因子表分解指定整数。",
    )
    return parser


def main() -> None:
    args = _build_parser().parse_args()
    primes, smallest_prime_factor = linear_sieve(args.limit)

    print(f"上界: {args.limit}")
    print(f"素数个数: {len(primes)}")
    print(f"素数列表: {primes}")

    if args.factorize is not None:
        if args.factorize > args.limit:
            print("分解整数超出当前最小质因子表范围，请增大 --limit。")
        else:
            factors = factorize_with_spf(args.factorize, smallest_prime_factor)
            print(f"{args.factorize} 的质因子分解: {factors}")


if __name__ == "__main__":
    main()
