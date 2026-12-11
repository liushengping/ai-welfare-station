# -*- coding: utf-8 -*-
"""基于仓库内已有的 feed.json / watcher/state.json 计算真实评测指标。

只读，不联网，不依赖密钥。输出 results/metrics.json 供 evaluation.md 引用。
运行: python results/compute_metrics.py
"""
import json
import os
import io
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(path):
    with io.open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return json.load(f)


def main():
    feed = load("feed.json").get("items", [])
    state = load("watcher/state.json")

    seen = state.get("seen", {})
    links = state.get("links", {})
    sources_ok = state.get("sources_ok", {})
    digest = state.get("digest", [])

    with_ai = [x for x in feed if isinstance(x.get("ai"), dict)]
    urgent = [x for x in with_ai if x["ai"].get("urgent")]
    with_deadline = [x for x in with_ai if x["ai"].get("deadline")]
    with_amount = [x for x in with_ai if x["ai"].get("amount")]

    vendors = Counter(x["ai"].get("vendor") for x in with_ai if x["ai"].get("vendor"))
    sources = Counter(x.get("s") or x.get("source") for x in feed if x.get("s") or x.get("source"))

    def is_ok(v):
        if isinstance(v, bool):
            return v
        if isinstance(v, (int, float)):
            return v == 1
        if isinstance(v, str):
            return v.strip() in ("1", "ok", "true")
        if isinstance(v, dict):
            return bool(v.get("ok"))
        return False

    ok = [k for k, v in sources_ok.items() if is_ok(v)]
    bad = [k for k, v in sources_ok.items() if k not in ok]

    metrics = {
        "data_source": "仓库内 feed.json 与 watcher/state.json（真实运行产物，非模拟数据）",
        "feed_items": len(feed),
        "feed_with_ai_verdict": len(with_ai),
        "ai_coverage_pct": round(len(with_ai) / len(feed) * 100, 1) if feed else 0,
        "urgent_items": len(urgent),
        "with_deadline": len(with_deadline),
        "with_amount": len(with_amount),
        "distinct_vendors": len(vendors),
        "top_vendors": vendors.most_common(10),
        "seen_entries": len(seen),
        "tracked_links": len(links),
        "configured_sources": len(sources_ok),
        "sources_ok": len(ok),
        "sources_degraded": len(bad),
        "degraded_source_names": bad,
        "digest_entries": len(digest),
    }
    out = os.path.join(ROOT, "results", "metrics.json")
    with io.open(out, "w", encoding="utf-8") as f:
        json.dump(metrics, f, ensure_ascii=False, indent=2)
    print(json.dumps(metrics, ensure_ascii=False, indent=2))
    print("\nwritten:", out)


if __name__ == "__main__":
    main()
