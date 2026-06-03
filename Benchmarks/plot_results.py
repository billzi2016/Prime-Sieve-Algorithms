"""读取 benchmark 结果并绘制图表。"""

from __future__ import annotations

import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path


def load_summary_rows(input_path: Path) -> list[dict[str, object]]:
    """读取 benchmark 汇总结果。

    支持两种输入：
    - benchmark_results.json
    - benchmark_results_summary.csv
    """

    if input_path.suffix.lower() == ".json":
        payload = json.loads(input_path.read_text(encoding="utf-8"))
        return list(payload.get("summary_results", []))

    if input_path.suffix.lower() == ".csv":
        with input_path.open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            rows = []
            for row in reader:
                rows.append(
                    {
                        "suite": row["suite"],
                        "category": row["category"],
                        "algorithm": row["algorithm"],
                        "input_label": row["input_label"],
                        "input_value": int(row["input_value"]),
                        "average_seconds": float(row["average_seconds"]),
                        "repeat_count": int(row["repeat_count"]),
                    }
                )
            return rows

    raise ValueError("仅支持 .json 或 .csv 结果文件。")


def plot_suite(rows: list[dict[str, object]], suite_name: str, output_dir: Path) -> None:
    """为指定 suite 绘制折线图与柱状图。"""

    try:
        import matplotlib.pyplot as plt
    except ModuleNotFoundError as exc:
        raise ModuleNotFoundError(
            "绘图需要 matplotlib。请先安装后再运行 plot_results.py。"
        ) from exc

    suite_rows = [row for row in rows if row["suite"] == suite_name]
    if not suite_rows:
        return

    by_algorithm: dict[str, list[dict[str, object]]] = defaultdict(list)
    for row in suite_rows:
        by_algorithm[str(row["algorithm"])].append(row)

    ordered_algorithms = sorted(by_algorithm)

    plt.figure(figsize=(10, 6))
    for algorithm in ordered_algorithms:
        series = sorted(by_algorithm[algorithm], key=lambda item: int(item["input_value"]))
        x_values = [int(item["input_value"]) for item in series]
        y_values = [float(item["average_seconds"]) for item in series]
        plt.plot(x_values, y_values, marker="o", label=algorithm)

    plt.title(f"{suite_name} benchmark line chart")
    plt.xlabel("Input value")
    plt.ylabel("Average seconds")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    line_path = output_dir / f"{suite_name}_line.png"
    plt.savefig(line_path, dpi=160)
    plt.close()

    # 柱状图选取每个 suite 的最大输入规模，便于横向比较。
    max_input_value = max(int(row["input_value"]) for row in suite_rows)
    latest_rows = [
        row
        for row in suite_rows
        if int(row["input_value"]) == max_input_value
    ]
    latest_rows.sort(key=lambda item: (str(item["category"]), str(item["algorithm"])))

    plt.figure(figsize=(10, 6))
    labels = [str(row["algorithm"]) for row in latest_rows]
    values = [float(row["average_seconds"]) for row in latest_rows]
    plt.bar(labels, values)
    plt.title(f"{suite_name} benchmark bar chart at input={max_input_value}")
    plt.xlabel("Algorithm")
    plt.ylabel("Average seconds")
    plt.xticks(rotation=25, ha="right")
    plt.tight_layout()
    bar_path = output_dir / f"{suite_name}_bar.png"
    plt.savefig(bar_path, dpi=160)
    plt.close()


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="读取 benchmark 结果并生成图表。")
    parser.add_argument(
        "--input",
        type=Path,
        default=Path(__file__).resolve().parent / "results" / "benchmark_results.json",
        help="benchmark 结果文件，可以是 JSON 或汇总 CSV。",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parent / "plots",
        help="图表输出目录。",
    )
    return parser


def main() -> None:
    args = _build_parser().parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    summary_rows = load_summary_rows(args.input)
    plot_suite(summary_rows, "sieve", args.output_dir)
    plot_suite(summary_rows, "primality", args.output_dir)

    print(f"图表已输出到: {args.output_dir}")


if __name__ == "__main__":
    main()
