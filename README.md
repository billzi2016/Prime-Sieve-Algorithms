# Prime Sieve Algorithms

面向素数筛法、素性判定、性能对比与数学背景说明的算法仓库。

## 项目概述

`Prime Sieve Algorithms` 旨在系统整理与实现一组具有代表性的素数相关算法，并把它们放进统一的知识框架中进行展示。仓库关注的不只是“如何写出一个能跑的算法”，还包括：

- 不同算法分别解决什么问题
- 它们在数学上属于确定性还是概率性方法
- 它们在工程上的性能差异从何而来
- 某些理论假设为什么会改变算法的解释边界

因此，本项目同时覆盖：

- 算法实现
- 数学说明
- benchmark 性能对比
- 图表可视化

---

## 核心分类

### Deterministic Hard

这一类方法强调无条件确定性，或者至少在数学结论上严格成立。

- `eratosthenes_sieve.py`
  - 基础版埃氏筛
  - List 优化版埃氏筛
  - Bit 优化版埃氏筛
- `linear_sieve.py`
  - 欧拉筛
  - 最小质因子表
- `aks_primality_test.py`
  - AKS 素性测试

### Probabilistic Soft

这一类方法强调工程效率，结论通常体现为高概率正确，或在特定理论前提下表现出条件性确定性。

- `fermat_primality_test.py`
  - 费马素性检验
  - 用于展示最基础的概率性测试思想
- `miller_rabin_prob.py`
  - 标准 Miller-Rabin 概率版
  - 通过测试轮数控制误判概率
- `miller_rabin_grh.py`
  - 基于 GRH 理论解释的固定基版本
  - 展示“有限基覆盖”与条件性确定性的关系

---

## 仓库结构

```text
Prime-Sieve-Algorithms/
├── Deterministic_Hard/
│   ├── eratosthenes_sieve.py
│   ├── linear_sieve.py
│   └── aks_primality_test.py
│
├── Probabilistic_Soft/
│   ├── fermat_primality_test.py
│   ├── miller_rabin_prob.py
│   └── miller_rabin_grh.py
│
├── Benchmarks/
│   ├── benchmark_runner.py
│   └── plot_results.py
│
├── LICENSE
├── PRD.md
├── TIME_SPACE_COMPLEXITY_ANALYSIS.md
├── riemann_hypothesis.md
└── README.md
```

---

## 素数分布的概率直觉与规律

### 1. 素数为什么越来越难找

素数不会停止出现，但会随着数值增大而越来越稀疏。也就是说：

- 小范围内，素数出现得相对频繁
- 大范围内，素数仍然无穷多，但单位区间中的密度会下降

这直接影响算法设计：

- 当目标是找出一个范围内的全部素数时，需要高效批量排除合数
- 当目标是判断一个很大的数是否为素数时，往往不能再用“整段枚举”的思路处理

### 2. 一个大数附近出现素数的近似概率

如果从宏观角度观察，一个接近 `n` 的大整数是素数的“平均密度”常用下面的量级理解：

```text
1 / ln(n)
```

这里的 `ln(n)` 是自然对数。它表达的是整体趋势，而不是对某一个具体整数的严格判定。

随着 `n` 增大：

- `ln(n)` 增大
- `1 / ln(n)` 变小

因此也就形成了“数越大，素数越稀疏”的整体图景。

### 3. 素数总量的近似规律

记 `π(n)` 为不大于 `n` 的素数个数，则素数定理给出经典近似：

```text
π(n) ~ n / ln(n)
```

它说明：

- 在 `1` 到 `n` 的范围内，素数总数大约与 `n / ln(n)` 同阶

这条规律对算法的价值不在于直接判断某个数是否为素数，而在于帮助理解：

- 一个范围里大约会有多少素数
- 筛法面对的候选密度如何变化
- benchmark 规模应如何设计

### 4. “概率直觉”不等于“随机决定”

说“一个接近 `n` 的数是素数的概率约为 `1 / ln(n)`”，并不意味着整数真的像掷骰子那样彼此独立地决定是否为素数。

素数分布始终受严格的整除结构约束：

- 大于 `2` 的偶数不可能是素数
- 大于 `5` 且末尾为 `5` 的整数不可能是素数
- 任何存在非平凡因子的整数都不可能是素数

所以，更准确的理解是：

- 素数在微观上具有复杂而严格的算术结构
- 但在宏观上，又呈现出可以用概率语言近似描述的密度规律

### 5. 这些规律和本项目算法的关系

这些分布规律决定了本项目中的两类算法为什么会走向不同方向：

- **筛法**处理的是“范围中的整体分布”
  - 埃氏筛关注倍数标记
  - 欧拉筛关注避免重复筛除
- **素性测试**处理的是“单个整数是否为素数”
  - 费马检验利用同余关系做快速过滤
  - Miller-Rabin 在更强结构下提高可靠性
  - AKS 提供无条件确定性判定

因此，素数分布的规律本身并不能直接判断单个整数是否为素数，但它决定了为什么不同任务需要不同算法。

---

## 快速开始

### 运行筛法

```bash
python3 Deterministic_Hard/eratosthenes_sieve.py --limit 100 --method list
python3 Deterministic_Hard/linear_sieve.py --limit 100 --factorize 84
```

### 运行素性测试

```bash
python3 Deterministic_Hard/aks_primality_test.py --number 97
python3 Probabilistic_Soft/fermat_primality_test.py --number 561 --rounds 10 --seed 42
python3 Probabilistic_Soft/miller_rabin_prob.py --number 2147483647 --rounds 10 --seed 42
python3 Probabilistic_Soft/miller_rabin_grh.py --number 97
```

### 运行 benchmark

```bash
python3 Benchmarks/benchmark_runner.py --repeats 3 --rounds 10
```

默认会在 `Benchmarks/results/` 下输出：

- `benchmark_results.json`
- `benchmark_results_raw.csv`
- `benchmark_results_summary.csv`

### 绘制图表

```bash
python3 Benchmarks/plot_results.py --input Benchmarks/results/benchmark_results.json
```

默认会在 `Benchmarks/plots/` 下生成：

- `sieve_line.png`
- `sieve_bar.png`
- `primality_line.png`
- `primality_bar.png`

---

## 工程说明

### 代码风格

项目中的 Python 文件遵循以下原则：

- 每个文件职责单一
- 提供可导入函数接口
- 同时支持命令行直接运行
- 使用较详细的中文注释解释关键步骤

### 依赖说明

- Python 3.10+ 推荐
- 算法脚本本身仅依赖标准库
- 绘图脚本需要 `matplotlib`

---

## 文档索引

- 项目需求文档：[PRD.md](./PRD.md)
- 数学背景说明：[riemann_hypothesis.md](./riemann_hypothesis.md)

---

## 当前完成情况

当前仓库已经包含：

- Hard / Soft 两类核心算法文件
- benchmark 与绘图脚本
- 项目 PRD
- README 主页
- RH / GRH 与 Miller-Rabin 的说明文档

后续如果继续扩展，可以考虑加入：

- 分段筛
- Pollard Rho
- Baillie-PSW
- 多语言实现版本
- 更完整的单元测试

---

## 项目定位总结

`Prime Sieve Algorithms` 不是单纯的刷题脚本集合，也不是以工业级密码学部署为目标的底层库。它更适合作为一个结构完整的算法项目，用来展示：

- 对素数问题的分类理解
- 对确定性与概率性方法的区分
- 对性能与理论边界的同时把握
