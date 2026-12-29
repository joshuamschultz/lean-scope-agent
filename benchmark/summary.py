"""Add up benchmark/results/runs.jsonl. Prints a table and writes summary.json."""

import json
import random
import statistics as st
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = [json.loads(x) for x in (HERE / "results/runs.jsonl").read_text().splitlines()]
AGENTS = ("simple-agent-2", "simple-agent-3")
MEASURES = {
    "first_window": lambda r: r["first_window"],
    "tokens_in": lambda r: r["tokens_in"],
    "seconds": lambda r: r["seconds"],
    "cost_usd": lambda r: r["cost_usd"],
    "steps": lambda r: r["steps"],
    "right": lambda r: r["right"],
    "right_skill": lambda r: r["skill"] in r["opened"] if r["skill"] else not r["opened"],
}


def spread(pairs: list[tuple[float, float]]) -> tuple[float, float]:
    """95% range of the change from version 2 to version 3, resampling matched runs."""
    rng = random.Random(1)
    changes = []
    for _ in range(2000):
        pick = rng.choices(pairs, k=len(pairs))
        changes.append(sum(b for _, b in pick) / sum(a for a, _ in pick) - 1)
    changes.sort()
    return changes[50], changes[1949]


def main() -> None:
    out: dict = {}
    for mode in ("fresh", "chat"):
        rows = {a: {(r["repeat"], r["task"]): r for r in RUNS
                    if r["agent"] == a and r["mode"] == mode} for a in AGENTS}
        keys = sorted(set(rows[AGENTS[0]]) & set(rows[AGENTS[1]]))
        out[mode] = {"runs_each": len(keys)}
        print(f"\n{mode}: {len(keys)} matched runs per agent")
        for name, measure in MEASURES.items():
            pairs = [(measure(rows[AGENTS[0]][k]), measure(rows[AGENTS[1]][k])) for k in keys]
            two, three = (st.mean(p[i] for p in pairs) for i in (0, 1))
            low, high = spread(pairs)
            out[mode][name] = {"v2": two, "v3": three, "change": three / two - 1,
                               "low": low, "high": high,
                               "v2_median": st.median(p[0] for p in pairs),
                               "v3_median": st.median(p[1] for p in pairs)}
            print(f"  {name:13} {two:11.4f} {three:11.4f}  {three / two - 1:+7.1%}"
                  f"  ({low:+.1%} to {high:+.1%})")
    picks = [r for r in RUNS if r["picked"]]
    needed = [r for r in picks if r["skill"]]
    out["jev"] = {
        "picks": len(picks), "needed": len(needed),
        "loaded_right_skill": sum(r["skill"] in r["picked"]["skills"] for r in needed),
        "median_loaded": st.median(len(r["picked"]["skills"]) for r in picks),
        "median_seconds": st.median(r["picked"]["seconds"] for r in picks),
        "mean_usd": st.mean(r["picked"]["tokens"] for r in picks) * 0.042 / 1e6,
        "by": sorted({r["picked"]["by"] for r in picks})}
    chat = {a: [[r["cost_usd"] for r in RUNS if r["agent"] == a and r["mode"] == "chat"
                 and r["position"] == i] for i in range(12)] for a in AGENTS}
    out["chat_cost_by_task"] = {a: [st.mean(x) for x in chat[a]] for a in AGENTS}
    scale = [json.loads(x) for x in (HERE / "results/scale.jsonl").read_text().splitlines()]
    out["scale"] = [{"skills": size, "runs_each": len(scale) // 8, **{
        f"{a}_{name}": st.mean(measure(r) for r in scale if r["agent"] == a and r["repeat"] == size)
        for a in AGENTS for name, measure in MEASURES.items()}}
        for size in sorted({r["repeat"] for r in scale})]
    for row in out["scale"]:
        print(row["skills"], "skills:", *(f"{a[-1]}: {row[a + '_first_window']:.0f} tokens "
              f"${row[a + '_cost_usd']:.4f}  right {row[a + '_right']:.0%}" for a in AGENTS))
    print("\njev:", out["jev"])
    print("chat cost by position:", {a: [round(x, 4) for x in v]
                                     for a, v in out["chat_cost_by_task"].items()})
    (HERE / "results/summary.json").write_text(json.dumps(out, indent=2) + "\n")


if __name__ == "__main__":
    main()
