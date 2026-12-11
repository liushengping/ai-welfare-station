# 评测：多源福利情报聚合与 LLM 过滤

> 本文所有数字均来自仓库内真实运行产物 `feed.json` 与 `watcher/state.json`，由 [`compute_metrics.py`](compute_metrics.py) 计算生成，**非模拟数据**。
> 重跑：`python results/compute_metrics.py` → 输出 `results/metrics.json`。

## 评测问题

1. 信息源覆盖：配置的源中有多少处于可用状态？
2. AI 过滤覆盖：上榜条目中有多少经过 LLM 语义判定？
3. 去重规模：长期运行累计的已见条目与追踪链接量级。

## 指标结果（截至 2026-12-11 的真实快照）

| 指标 | 数值 | 说明 |
|---|---|---|
| 配置信息源数 | 16 | `sources_ok` 键数 |
| 可用信息源数 | 16 | 全部返回 ok |
| 源可用率 | 100% | 16/16 |
| 榜单条目数 | 60 | `feed.json.items` |
| 带 AI 判定的条目 | 60 | 含 vendor / amount / value 等字段 |
| AI 判定覆盖率 | 100% | 60/60 |
| 识别为紧急的条目 | 8 | `ai.urgent=true` |
| 带额度信息的条目 | 54 | `ai.amount` 非空 |
| 覆盖厂商数 | 50 | 去重后 vendor 计数 |
| 累计去重条目 | 1449 | `state.seen` |
| 累计追踪链接 | 1413 | `state.links` |
| 日报聚合条数 | 2 | `state.digest` |

## 方法说明

- **数据口径**：`seen` / `links` 为 watcher 长期运行的去重状态，反映历史累计规模；`feed` 为当前榜单快照。
- **判定字段**：GLM 免费模型逐条输出 `vendor` / `amount` / `value` / `urgent` / `deadline`；覆盖率按字段是否为空统计。
- **源可用性**：`sources_ok` 中值为 `'1'` 记为可用（脚本已兼容布尔/字符串/数字三种表示）。

## 局限与后续工作

- 当前指标为**覆盖度与规模指标**，尚缺 LLM 分类准确率的金标准。下一步：人工标注 100 条候选，计算 precision / recall。
- 源可用率是某一时刻快照，长期稳定性需按时间序列统计。
- 社区源（TG / linux.do）受平台策略影响，存在间歇性不可用风险，脚本已做镜像与重试兜底。
