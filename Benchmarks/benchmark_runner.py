"""运行素数算法 benchmark 并导出结果。"""

from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from Deterministic_Hard.aks_primality_test import is_prime as aks_is_prime
from Deterministic_Hard.eratosthenes_sieve import basic_eratosthenes
from Deterministic_Hard.eratosthenes_sieve import bit_optimized_sieve
from Deterministic_Hard.eratosthenes_sieve import list_optimized_sieve
from Deterministic_Hard.linear_sieve import generate_primes as linear_sieve_primes
from Probabilistic_Soft.fermat_primality_test import is_probable_prime as fermat_is_prime
from Probabilistic_Soft.miller_rabin_grh import is_prime_under_grh
from Probabilistic_Soft.miller_rabin_prob import is_probable_prime as mr_prob_is_prime


@dataclass(frozen=True)
class BenchmarkCase:
    label: str
    value: int


@dataclass(frozen=True)
class AlgorithmSpec:
    suite: str
    category: str
    name: str
    runner: object


def default_sieve_cases() -> list[BenchmarkCase]:
    return [
        BenchmarkCase(label="1e4", value=10_000),
        BenchmarkCase(label="5e4", value=50_000),
        BenchmarkCase(label="1e5", value=100_000),
    ]


def default_primality_cases() -> list[BenchmarkCase]:
    return [
        BenchmarkCase(label="prime_97", value=97),
        BenchmarkCase(label="composite_221", value=221),
        BenchmarkCase(label="carmichael_561", value=561),
        BenchmarkCase(label="prime_1009", value=1_009),
        BenchmarkCase(label="composite_1025", value=1_025),
    ]


def build_algorithms(prob_rounds: int) -> list[AlgorithmSpec]:
    return [
        AlgorithmSpec("sieve", "Hard", "eratosthenes_basic", basic_eratosthenes),
        AlgorithmSpec("sieve", "Hard", "eratosthenes_list", list_optimized_sieve),
        AlgorithmSpec("sieve", "Hard", "eratosthenes_bit", bit_optimized_sieve),
        AlgorithmSpec("sieve", "Hard", "linear_sieve", linear_sieve_primes),
        AlgorithmSpec("primality", "Hard", "aks", aks_is_prime),
        AlgorithmSpec("primality", "Soft", "fermat", lambda n: fermat_is_prime(n, rounds=prob_rounds, seed=42)),
        AlgorithmSpec("primality", "Soft", "miller_rabin_prob", lambda n: mr_prob_is_prime(n, rounds=prob_rounds, seed=42)),
        AlgorithmSpec("primality", "Soft", "miller_rabin_grh", is_prime_under_grh),
    ]


def run_single_benchmark(algorithm: AlgorithmSpec, case: BenchmarkCase) -> dict[str, object]:
    started_at = time.perf_counter()
    result = algorithm.runner(case.value)
    elapsed_seconds = time.perf_counter() - started_at

    # 对不同类型算法统一记录“结果规模”，便于后续检查 benchmark 是否真的执行了。
    if isinstance(result, list):
        result_summary = len(result)
    else:
        result_summary = int(bool(result))

    return {
        "suite": algorithm.suite,
        "category": algorithm.category,
        "algorithm": algorithm.name,
        "input_label": case.label,
        "input_value": case.value,
        "elapsed_seconds": elapsed_seconds,
        "result_summary": result_summary,
    }


def aggregate_rows(rows: list[dict[str, object]]) -> list[dict[str, object]]:
    grouped: dict[tuple[str, str, str, str, int], list[float]] = {}

    for row in rows:
        key = (
            str(row["suite"]),
            str(row["category"]),
            str(row["algorithm"]),
            str(row["input_label"]),
            int(row["input_value"]),
        )
        grouped.setdefault(key, []).append(float(row["elapsed_seconds"]))

    summary_rows: list[dict[str, object]] = []
    for key, values in grouped.items():
        suite, category, algorithm, input_label, input_value = key
        average = sum(values) / len(values)
        summary_rows.append(
            {
                "suite": suite,
                "category": category,
                "algorithm": algorithm,
                "input_label": input_label,
                "input_value": input_value,
                "average_seconds": average,
                "repeat_count": len(values),
            }
        )

    summary_rows.sort(key=lambda row: (row["suite"], row["input_value"], row["algorithm"]))
    return summary_rows


def write_json(output_path: Path, raw_rows: list[dict[str, object]], summary_rows: list[dict[str, object]]) -> None:
    payload = {
        "project": "Prime Sieve Algorithms",
        "raw_results": raw_rows,
        "summary_results": summary_rows,
    }
    output_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def write_csv(output_path: Path, rows: list[dict[str, object]]) -> None:
    if not rows:
        return

    fieldnames = list(rows[0].keys())
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="运行 Prime Sieve Algorithms 的 benchmark。")
    parser.add_argument(
        "--repeats",
        type=int,
        default=3,
        help="每个算法与输入组合重复运行次数。",
    )
    parser.add_argument(
        "--rounds",
        type=int,
        default=10,
        help="概率算法的测试轮数。",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=PROJECT_ROOT / "Benchmarks" / "results",
        help="结果输出目录。",
    )
    return parser


def main() -> None:
    args = _build_parser().parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    algorithms = build_algorithms(prob_rounds=args.rounds)
    sieve_cases = default_sieve_cases()
    primality_cases = default_primality_cases()

    raw_rows: list[dict[str, object]] = []

    for _ in range(args.repeats):
        for algorithm in algorithms:
            cases = sieve_cases if algorithm.suite == "sieve" else primality_cases
            for case in cases:
                raw_rows.append(run_single_benchmark(algorithm, case))

    summary_rows = aggregate_rows(raw_rows)

    json_path = args.output_dir / "benchmark_results.json"
    raw_csv_path = args.output_dir / "benchmark_results_raw.csv"
    summary_csv_path = args.output_dir / "benchmark_results_summary.csv"

    write_json(json_path, raw_rows, summary_rows)
    write_csv(raw_csv_path, raw_rows)
    write_csv(summary_csv_path, summary_rows)

    print(f"已写入 JSON: {json_path}")
    print(f"已写入原始 CSV: {raw_csv_path}")
    print(f"已写入汇总 CSV: {summary_csv_path}")


if __name__ == "__main__":
    main()
