"""埃拉托斯特尼筛法的多种实现。

本文件提供三种版本：
1. 基础版：直接维护长度为 n + 1 的布尔表。
2. List 优化版：只维护奇数，减少一半空间和大部分无效遍历。
3. Bit 优化版：使用整数位集压缩奇数状态，进一步降低空间占用。

所有实现都返回“不大于 n 的所有素数列表”。
"""

from __future__ import annotations

import argparse
from math import isqrt


def basic_eratosthenes(n: int) -> list[int]:
    """基础版埃氏筛。

    思路：
    - 先假设 2 到 n 全部是素数。
    - 从最小素数 2 开始，把它的倍数标记为合数。
    - 只需要筛到 sqrt(n)，因为更大的合数一定已经有更小因子。
    """

    if n < 2:
        return []

    is_prime = [True] * (n + 1)
    is_prime[0] = False
    is_prime[1] = False

    for prime in range(2, isqrt(n) + 1):
        if not is_prime[prime]:
            continue

        # 从 prime * prime 开始即可：
        # 因为比它更小的倍数，例如 prime * 2、prime * 3，
        # 一定已经在更小因子那里被标记过了。
        for multiple in range(prime * prime, n + 1, prime):
            is_prime[multiple] = False

    return [value for value, prime_flag in enumerate(is_prime) if prime_flag]


def list_optimized_sieve(n: int) -> list[int]:
    """只存奇数的 List 优化版筛法。

    设计原因：
    - 除 2 之外，所有偶数都不可能是素数。
    - 因此只维护奇数状态，空间近似减半。
    - 索引 i 对应的奇数为 2 * i + 3，即：
      i = 0 -> 3
      i = 1 -> 5
      i = 2 -> 7
    """

    if n < 2:
        return []
    if n == 2:
        return [2]

    odd_count = ((n - 3) // 2) + 1
    is_prime_odd = [True] * odd_count
    limit = isqrt(n)

    for index in range(((limit - 3) // 2) + 1):
        if not is_prime_odd[index]:
            continue

        prime = 2 * index + 3
        start = (prime * prime - 3) // 2

        # 只跳奇数倍，因此步长直接用 prime。
        for composite_index in range(start, odd_count, prime):
            is_prime_odd[composite_index] = False

    primes = [2]
    primes.extend(
        2 * index + 3
        for index, prime_flag in enumerate(is_prime_odd)
        if prime_flag
    )
    return primes


def _bit_is_set(bitset: int, index: int) -> bool:
    """判断位集中的某一位是否仍为 1。"""

    return ((bitset >> index) & 1) == 1


def bit_optimized_sieve(n: int) -> list[int]:
    """位集压缩版埃氏筛。

    设计思路：
    - 依然只保存奇数。
    - 但不再使用 list[bool]，而是把每个奇数的状态压进一个整数的某一位。
    - 第 i 位为 1 表示“当前仍认为对应奇数是素数”。

    这个版本的重点在于展示“位压缩思想”，在 Python 中不一定总是更快，
    但在空间表达上更接近底层 bitset。
    """

    if n < 2:
        return []
    if n == 2:
        return [2]

    odd_count = ((n - 3) // 2) + 1

    # 初始时把所有奇数都视为候选素数，因此全部设为 1。
    bitset = (1 << odd_count) - 1
    limit = isqrt(n)

    for index in range(((limit - 3) // 2) + 1):
        if not _bit_is_set(bitset, index):
            continue

        prime = 2 * index + 3
        start = (prime * prime - 3) // 2

        for composite_index in range(start, odd_count, prime):
            bitset &= ~(1 << composite_index)

    primes = [2]
    for index in range(odd_count):
        if _bit_is_set(bitset, index):
            primes.append(2 * index + 3)
    return primes


def generate_primes(n: int) -> list[int]:
    """项目默认导出的筛法接口。

    这里默认使用 List 优化版，原因是：
    - 结构清晰
    - 可读性高
    - 性能和空间表现都比较平衡
    """

    return list_optimized_sieve(n)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="运行不同版本的埃氏筛法。")
    parser.add_argument("--limit", type=int, default=100, help="筛选上界，默认 100。")
    parser.add_argument(
        "--method",
        choices=("basic", "list", "bit"),
        default="list",
        help="选择筛法实现版本。",
    )
    return parser


def main() -> None:
    args = _build_parser().parse_args()
    method_map = {
        "basic": basic_eratosthenes,
        "list": list_optimized_sieve,
        "bit": bit_optimized_sieve,
    }
    solver = method_map[args.method]
    primes = solver(args.limit)
    print(f"方法: {args.method}")
    print(f"上界: {args.limit}")
    print(f"素数个数: {len(primes)}")
    print(f"素数列表: {primes}")


if __name__ == "__main__":
    main()
