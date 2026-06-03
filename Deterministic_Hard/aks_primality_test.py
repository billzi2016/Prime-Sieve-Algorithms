"""AKS 素性测试的教学型实现。

说明：
- AKS 是无条件确定性的素性测试。
- 但它的理论意义远高于工程实用性。
- 本实现重点放在“结构可读、步骤清晰、注释完整”，不追求大规模输入性能。
"""

from __future__ import annotations

import argparse
import math


def integer_nth_root(value: int, n: int) -> int:
    """返回 value 的 n 次整数根下取整。"""

    if value < 2:
        return value

    low = 1
    high = 1 << ((value.bit_length() + n - 1) // n)

    while low <= high:
        middle = (low + high) // 2
        power = middle**n
        if power == value:
            return middle
        if power < value:
            low = middle + 1
        else:
            high = middle - 1

    return high


def is_perfect_power(number: int) -> bool:
    """判断 number 是否可写成 a^b（其中 b > 1）。"""

    if number < 4:
        return False

    # 如果 n = a^b，则 b 不会超过 log2(n)。
    for exponent in range(2, number.bit_length() + 1):
        root = integer_nth_root(number, exponent)
        if root > 1 and root**exponent == number:
            return True
    return False


def multiplicative_order_exceeds_limit(number: int, r: int, limit: int) -> bool:
    """判断 ord_r(number) 是否大于给定上界。

    如果存在 1 <= k <= limit 使得 number^k ≡ 1 (mod r)，
    那么乘法阶就不够大，不满足 AKS 中寻找 r 的条件。
    """

    if math.gcd(number, r) != 1:
        return False

    for exponent in range(1, limit + 1):
        if pow(number, exponent, r) == 1:
            return False
    return True


def find_smallest_r(number: int) -> int:
    """寻找满足 ord_r(number) > log2(number)^2 的最小 r。"""

    limit = max(1, number.bit_length() ** 2)
    r = 2
    while True:
        if multiplicative_order_exceeds_limit(number, r, limit):
            return r
        r += 1


def euler_phi(number: int) -> int:
    """计算欧拉函数 phi(number)。"""

    result = number
    remaining = number
    factor = 2

    while factor * factor <= remaining:
        if remaining % factor == 0:
            while remaining % factor == 0:
                remaining //= factor
            result -= result // factor
        factor += 1

    if remaining > 1:
        result -= result // remaining

    return result


def poly_multiply_mod(
    left: list[int],
    right: list[int],
    r: int,
    modulus: int,
) -> list[int]:
    """在模 (x^r - 1, modulus) 下做多项式乘法。

    因为 x^r ≡ 1 (mod x^r - 1)，
    所以指数超出 r 的部分会“绕回去”，形成循环卷积。
    """

    result = [0] * r
    for left_index, left_value in enumerate(left):
        if left_value == 0:
            continue
        for right_index, right_value in enumerate(right):
            if right_value == 0:
                continue
            result_index = (left_index + right_index) % r
            result[result_index] = (
                result[result_index] + left_value * right_value
            ) % modulus
    return result


def poly_pow_mod(base: list[int], exponent: int, r: int, modulus: int) -> list[int]:
    """在模 (x^r - 1, modulus) 下做多项式快速幂。"""

    result = [0] * r
    result[0] = 1
    current = base[:]
    remaining = exponent

    while remaining > 0:
        if remaining & 1:
            result = poly_multiply_mod(result, current, r, modulus)
        current = poly_multiply_mod(current, current, r, modulus)
        remaining >>= 1

    return result


def check_polynomial_congruence(number: int, r: int, a: int) -> bool:
    """检查 (x + a)^n ≡ x^n + a (mod x^r - 1, n) 是否成立。"""

    base = [0] * r
    base[0] = a % number
    base[1 % r] = 1

    left = poly_pow_mod(base, number, r, number)

    right = [0] * r
    right[0] = a % number
    right[number % r] = (right[number % r] + 1) % number

    return left == right


def is_prime(number: int) -> bool:
    """AKS 素性测试主函数。"""

    if number < 2:
        return False
    if number in (2, 3):
        return True
    if number % 2 == 0:
        return False

    # 第一步：若 n 是完全幂，则它一定不是素数。
    if is_perfect_power(number):
        return False

    # 第二步：寻找满足乘法阶条件的最小 r。
    r = find_smallest_r(number)

    # 第三步：检查 gcd(a, n) 是否暴露出非平凡因子。
    for candidate in range(2, r + 1):
        divisor = math.gcd(candidate, number)
        if 1 < divisor < number:
            return False

    # 第四步：若 n <= r，则 n 必为素数。
    # 这是 AKS 证明中的一个关键结论。
    if number <= r:
        return True

    # 第五步：做多项式同余检验。
    # 这里只检查到 floor(sqrt(phi(r)) * log2(n))。
    limit = int(math.floor(math.sqrt(euler_phi(r)) * math.log2(number)))
    for a in range(1, limit + 1):
        if not check_polynomial_congruence(number, r, a):
            return False

    return True


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="运行 AKS 素性测试。")
    parser.add_argument("--number", type=int, default=97, help="待判定整数。")
    return parser


def main() -> None:
    args = _build_parser().parse_args()
    result = is_prime(args.number)
    print(f"输入整数: {args.number}")
    print(f"AKS 判定结果: {'素数' if result else '合数'}")


if __name__ == "__main__":
    main()
