# 复现指南

本仓库的评测结果来自真实运行产物，按以下步骤可独立复现。

## 复现评测指标（无需密钥、无需联网）

```bash
python results/compute_metrics.py
```

输出 `results/metrics.json`，字段与 `results/evaluation.md` 的表格一一对应。数据源为仓库内已提交的 `feed.json` 与 `watcher/state.json`。

## 复现一轮抓取（需要联网，密钥可选）

```bash
cd watcher
python watch.py            # 抓一轮；新活动推送 + 写入 ../feed.json
python watch.py --test-push # 仅测试推送通道
```

- LLM 过滤为可选项：未配置 `ZHIPU_API_KEY` 时自动降级为纯关键词模式（fail-open），不会中断。
- 密钥仅通过环境变量或 GitHub secret 提供，不写入仓库；本机可用 gitignore 的 `apikey.local`。

## 复现在线站点

```bash
python -m http.server 8765
# 浏览器打开 http://127.0.0.1:8765/index.html
```

在线版见 <https://liushengping.github.io/ai-welfare-station/>。

## 数据口径说明

- `state.seen` / `state.links` 是长期累计的去重状态，数值随时间增长属正常。
- 不同时间复现时，指标数值会随新抓取而上升；`evaluation.md` 记录的是 2026-12-11 的快照。
