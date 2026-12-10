"""Shared setup for scoring: the first project's code (pinned), the frozen test set, the seven setups."""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UP = (ROOT / os.environ.get("UPSTREAM", "upstream")).resolve()
sys.path.insert(0, str(UP))
from harness import agent, gemini  # noqa: E402,F401
from harness.retrieval import Search  # noqa: E402
from harness.score import section_refs  # noqa: E402,F401

TEST = UP / "eval" / "testset_v1.jsonl"
FROZEN = "8653172d8d76c56a5333d64b2271b0933596aeb88c64dd40a4aaf1c5e871fd85"
assert hashlib.sha256(TEST.read_bytes()).hexdigest() == FROZEN, "test set differs from the frozen v1"
TESTS = {json.loads(l)["id"]: json.loads(l) for l in TEST.read_text().splitlines() if l.strip()}
# Smoke tests: score only the questions in a small run's contexts.jsonl, and write results elsewhere.
if os.environ.get("SUBSET_FROM"):
    _keep = {json.loads(l)["id"] for l in (ROOT / os.environ["SUBSET_FROM"]).read_text().splitlines() if l.strip()}
    TESTS = {k: v for k, v in TESTS.items() if k in _keep}
RES = ROOT / os.environ.get("RESULTS_DIR", "results")
RES.mkdir(parents=True, exist_ok=True)

ANSWERABLE = {"calc", "fact", "apply", "year", "pending", "brief"}   # 317 questions that should be answered


# (number, run name, model, how it gets the law, new in this project?)
SETUPS = [
    (0, "qwen3.5-4b-base__plain", "base", "none (model alone)", False),
    (1, "qwen3.5-4b-base__calc", "base", "none", True),
    (2, "qwen3.5-4b-base__tools", "base", "agentic search", False),
    (3, "qwen3.5-4b-base__rag", "base", "strong RAG", True),
    (4, "qwen35-4b-sa-tax-ft__calc", "ft", "none", True),
    (5, "qwen35-4b-sa-tax-ft__tools", "ft", "agentic search", False),
    (6, "qwen35-4b-sa-tax-ft__rag", "ft", "strong RAG", True),
    # added 10 Dec 2026 after the smoke test (DESIGN.md, Deviations): setup 2 rerun with the memory fix
    (7, "qwen3.5-4b-base__agentic", "base", "agentic search", True),
]
LABEL = {0: "Base, model alone", 1: "Base + calculator", 2: "Base + agentic search + calculator",
         3: "Base + strong RAG + calculator", 4: "Fine-tuned + calculator",
         5: "Fine-tuned + agentic search + calculator (published)", 6: "Fine-tuned + strong RAG + calculator",
         7: "Base + agentic search + calculator (rerun, memory fixed)"}
BY_NUM = {s[0]: s for s in SETUPS}

# Judges: the same two models as the first project, each question always marked by the same one.
JUDGES = os.environ.get("JUDGE_MODELS", "gemini-3.1-flash-lite,gemini-3.1-flash-lite-preview").split(",")


def judge_for(tid: str) -> str:
    return JUDGES[int(hashlib.sha256(tid.encode()).hexdigest(), 16) % len(JUDGES)]


def gen_path(num: int, runs_dir: str = "runs") -> Path:
    _, name, _, _, new = BY_NUM[num]
    return ROOT / (runs_dir if new else "runs") / f"{name}.jsonl"


def load_gens(path: Path) -> dict:
    return {json.loads(l)["id"]: json.loads(l) for l in path.read_text().splitlines() if l.strip()}


def load_contexts(runs_dir: str = "runs") -> dict:
    p = ROOT / runs_dir / "contexts.jsonl"
    return {json.loads(l)["id"]: json.loads(l) for l in p.read_text().splitlines() if l.strip()} if p.exists() else {}
