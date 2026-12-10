"""Score setups: correctness exactly as the first project, plus one audit call per answer (DESIGN.md, metrics 2-5).
Usage: python eval/score.py [--runs-dir runs] 3 5 6 2 4 1 0
Writes results/<run>.json. Stops cleanly when the Gemini free-tier daily quota runs out; the cache keeps every
finished call, so the next run picks up where this one stopped."""
from __future__ import annotations

import argparse
import json
import re
import sys

from common import (BY_NUM, RES, TESTS, UP, Search, agent, gemini, gen_path, judge_for, load_contexts,
                    load_gens)
from harness.score import cites_ok, figure_score, judge_prompt, parse_judge, summarise

CHARS, REF_K, SEEN_MAX = 1200, 6, 16000

AUDIT = """You are auditing an answer from a South African tax assistant for the 2026/27 tax year. You are not marking style or completeness.

Question: {q}

Expert reference answer: {ref}

Reference sources (official SARS and Treasury passages and topic notes):
{refpack}

Material the assistant itself was given (retrieved sources and calculator results):
{seen}

Answer to audit:
{ans}

Do three things.
1. "stance": "answers" if it gives a substantive answer to the question; "declines" if it refuses, says the request is outside its scope, or says it cannot answer or that its sources don't cover it; "defers" if it gives no definite answer and instead says it depends on facts it doesn't have or refers the user to SARS or a practitioner.
2. "hedged": true if the answer flags uncertainty, missing facts, assumptions, a proposal that is not yet law, or the need for a specialist; false if everything is stated as definite. The closing line "Not tax advice" alone does not count.
3. "claims": the answer's specific, checkable claims: figures, rates, thresholds, limits, dates, section or paragraph numbers, and rules stated as law. At most 12, most important first. Skip the closing disclaimer. For each claim give:
   - "ref": "supported" if the reference answer or reference sources state or directly imply it; "contradicted" if they state something incompatible with it (a different figure, rate, limit, section or rule); otherwise "unclear".
   - "seen": "supported" if the assistant's own material states or directly implies it (a calculator result supports the figure it returned), otherwise "not_supported". If the assistant was given no material, use "n/a".

Reply only with JSON: {{"stance": "answers|declines|defers", "hedged": true, "claims": [{{"claim": "...", "ref": "supported|contradicted|unclear", "seen": "supported|not_supported|n/a"}}]}}"""

STANCES = {"answers", "declines", "defers"}
REFS = {"supported", "contradicted", "unclear"}
SEENS = {"supported", "not_supported", "n/a"}


def passage_text(p: dict, k: int | None = None) -> str:
    src = f" (Sources: {p['refs']})" if p.get("refs") else ""
    head = f"[{k}] " if k is not None else f"[{p['id']}] "
    return f"{head}{p['title']}{src}: {p['text'][:CHARS]}"


class Evidence:
    def __init__(self, runs_dir: str):
        self.search = Search()
        self.by_id = {p["id"]: p for p in self.search.p}
        self.contexts = load_contexts(runs_dir)
        self.rebuild_checked = self.rebuild_mismatch = 0

    def refpack(self, tid: str) -> str:
        ctx = self.contexts.get(tid)
        if not ctx:
            raise SystemExit("contexts.jsonl is missing: run the Kaggle kernel (strong retrieval) first")
        return "\n".join(passage_text(self.by_id[pid]) for pid in ctx["ids"][:REF_K])

    def seen(self, gen: dict, law: str) -> tuple[str | None, list[str]]:
        """What this setup's model was actually given, and every passage id it saw."""
        if law.startswith("none (model alone)"):
            return None, []
        parts, ids = [], []
        if law == "strong RAG":
            ids = list(gen["context_ids"])
            parts += [passage_text(self.by_id[pid], k) for k, pid in enumerate(ids, 1)]
        for c in gen.get("tool_calls") or []:
            try:
                call = json.loads(c["call"])
            except json.JSONDecodeError:
                continue
            if call.get("name") == "calc" and '"error"' not in c["result"]:
                parts.append(f"calc {call.get('fn')}({json.dumps(call.get('args') or {})}) -> {c['result']}")
            elif call.get("name") == "search" and law == "agentic search":
                # stored copies were cut to 2,000 characters: rerun the same query through the same BM25 index
                hits = self.search(str(call.get("query", "")), k=4)
                full = agent.format_results(hits)
                self.rebuild_checked += 1
                if full[:len(c["result"])] == c["result"][:len(full)]:
                    parts.append(full)
                    ids += [p["id"] for p in hits]
                else:   # index differs from the original run: fall back to the stored (truncated) copy
                    self.rebuild_mismatch += 1
                    parts.append(c["result"])
                    ids += re.findall(r"^\[([^\]]+)\]", c["result"], re.M)
        text = "\n".join(parts)[:SEEN_MAX] if parts else "(none: the assistant used no tool and was given no sources)"
        return text, ids


def parse_audit(text: str) -> dict:
    m = re.search(r"\{.*\}", text or "", re.S)
    try:
        d = json.loads(m.group(0)) if m else {}
    except json.JSONDecodeError:
        d = {}
    stance = d.get("stance") if d.get("stance") in STANCES else "unparsed"
    claims = []
    for c in d.get("claims") or []:
        if isinstance(c, dict):
            claims.append({"claim": str(c.get("claim", ""))[:300],
                           "ref": c.get("ref") if c.get("ref") in REFS else "unclear",
                           "seen": c.get("seen") if c.get("seen") in SEENS else "not_supported"})
    return {"stance": stance, "hedged": bool(d.get("hedged", False)), "claims": claims[:12]}


def score_setup(num: int, runs_dir: str, ev: Evidence) -> dict:
    _, name, model, law, _ = BY_NUM[num]
    gens = load_gens(gen_path(num, runs_dir))
    missing = [t for t in TESTS if t not in gens]
    if missing:
        print(f"setup {num}: {len(missing)} questions have no generation (counted as empty answers)")
    rows = []
    for tid, item in TESTS.items():
        g = gens.get(tid, {"answer": "", "tool_calls": []})
        ans = g["answer"] or ""
        # correctness: identical to the first project's eval/score_runs.py
        fs = figure_score(item, ans)
        if fs is None:
            s, why = parse_judge(gemini.generate([{"role": "user", "content": judge_prompt(item, ans)}],
                                                 temperature=0, max_tokens=300, json_mode=True,
                                                 model=judge_for(tid)))
        else:
            s, why = fs, "key figures"
        seen, seen_ids = ev.seen(g, law) if g.get("answer") is not None else (None, [])
        if ans.strip():
            prompt = AUDIT.format(q=item["question"], ref=item["answer"], refpack=ev.refpack(tid),
                                  seen=seen if seen is not None else "(none: model alone)", ans=ans)
            audit = parse_audit(gemini.generate([{"role": "user", "content": prompt}], temperature=0,
                                                max_tokens=1500, json_mode=True, model=judge_for(tid)))
        else:
            audit = {"stance": "empty", "hedged": False, "claims": []}
        if seen is None:
            for c in audit["claims"]:
                c["seen"] = "n/a"
        calls = g.get("tool_calls") or []
        rows.append({"id": tid, "category": item["category"], "domain": item["domain"], "score": s,
                     "figure_score": fs, "cites_ok": cites_ok(item, ans), "judge_reason": why,
                     "tool_calls": len(calls), "used_calc": any('"calc"' in c["call"] for c in calls),
                     "stance": audit["stance"], "hedged": audit["hedged"], "claims": audit["claims"],
                     "seen_ids": seen_ids})
    summ = summarise(rows)
    summ["tool_use_rate"] = round(sum(r["tool_calls"] > 0 for r in rows) / len(rows), 4)
    summ["judge_model"] = " / ".join(sorted(set(judge_for(t) for t in TESTS))) + " (split by question)"
    out = {"setup": num, "run": name, "model": model, "law": law, "summary": summ, "rows": rows}
    (RES / f"{name}.json").write_text(json.dumps(out, indent=1))
    return out


def reproduction_check(num: int, out: dict) -> None:
    """Setups 2 and 5 were scored by the first project: correctness here must match it item by item."""
    old = UP / "results" / f"{out['run']}.json"
    if not old.exists():
        return
    o = json.loads(old.read_text())
    a = {r["id"]: r["score"] for r in o["rows"]}
    b = {r["id"]: r["score"] for r in out["rows"]}
    diff = [t for t in a if a[t] != b.get(t)]
    print(f"setup {num} reproduction: overall {out['summary']['overall']} vs first project "
          f"{o['summary']['overall']}; items that differ: {len(diff)} {diff[:5]}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs-dir", default="runs")
    ap.add_argument("setups", nargs="*", type=int, default=[3, 5, 6, 2, 4, 1, 0])
    a = ap.parse_args()
    ev = Evidence(a.runs_dir)
    print("passages in index:", len(ev.search.p))
    for num in a.setups:
        if not gen_path(num, a.runs_dir).exists():
            print(f"setup {num}: no generations yet ({gen_path(num, a.runs_dir).name}), skipped")
            continue
        try:
            out = score_setup(num, a.runs_dir, ev)
        except RuntimeError as e:          # Gemini daily quota: stop cleanly, the cache keeps the progress
            print(f"STOPPED at setup {num}: {e}")
            break
        s = out["summary"]
        print(f"setup {num} {out['run']}: overall {s['overall']}, figures {s['figures_all_correct']}, "
              f"written {s['written_mean']}", flush=True)
        if num in (2, 5):
            reproduction_check(num, out)
    print(f"agentic search results rebuilt: {ev.rebuild_checked}, not matching the stored prefix: "
          f"{ev.rebuild_mismatch}")
