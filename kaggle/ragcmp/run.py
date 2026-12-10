"""Kaggle kernel: the four new setups of the RAG vs fine-tuning comparison (see DESIGN.md).

1. Strong retrieval once for every test question: BM25 top 50 + dense top 50 (bge-base-en-v1.5), re-ranked by a
   cross-encoder (bge-reranker-v2-m3); top 8 kept. Both models later see exactly these passages.
2. For each (model, mode) in CONFIG["runs"], generate answers to the frozen test set:
   - mode "rag":  passages in the user message, calculator tool only (no search);
   - mode "calc": no passages, calculator tool only;
   - mode "agentic": the first project's loop unchanged (model searches with BM25 and calls the calculator).
Memory: batches are capped by total tokens, so long prompts go in small batches and memory doesn't run out (the
first project used a fixed 8 per batch; long prompts ran out of memory and came back as empty answers). If memory
runs out anyway, the batch is split and retried outside the exception handler, and every lost answer is logged.
Code, test set, knowledge base and calculator come from the sa-tax-bundle dataset (the first project's bundle).
Writes /kaggle/working/contexts.jsonl and <tag>__<mode>.jsonl (one generation per question)."""
CONFIG = {}
import gc, glob, json, os, subprocess, sys, time, zipfile
from pathlib import Path

BASE_MODEL = CONFIG.get("model", "Qwen/Qwen3.5-4B")
ADAPTER = CONFIG.get("adapter", "EmperiusG/sa-tax-assistant-lora")
TAGS = {"base": "qwen3.5-4b-base", "ft": "qwen35-4b-sa-tax-ft"}       # same names as the first project's runs
RUNS = CONFIG.get("runs", [["base", "rag"], ["base", "agentic"], ["base", "calc"], ["ft", "rag"], ["ft", "calc"]])
SPLIT = CONFIG.get("split", False)     # True = one copy across both GPUs; default as the first project
LIMIT = CONFIG.get("limit")
K, CAND, CHARS = 8, 50, 1200
DENSE = "BAAI/bge-base-en-v1.5"
DENSE_QUERY = "Represent this sentence for searching relevant passages: "
RERANK = "BAAI/bge-reranker-v2-m3"
OUT = Path("/kaggle/working")
T0 = time.time()


def log(*a):
    print(f"[{(time.time() - T0) / 60:6.1f} min]", *a, flush=True)


def find_bundle() -> Path:
    for root in glob.glob("/kaggle/input/**/harness", recursive=True):
        return Path(root).parent
    dest = Path("/kaggle/working/bundle")
    for z in glob.glob("/kaggle/input/**/*.zip", recursive=True):
        with zipfile.ZipFile(z) as f:
            f.extractall(dest / Path(z).stem)
    for root in glob.glob(str(dest) + "/**/harness", recursive=True):
        return Path(root).parent
    raise SystemExit("bundle not found: " + str(glob.glob("/kaggle/input/**", recursive=True)[:50]))


def pip(*pkgs):
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", *pkgs], check=False)


pip("rank_bm25", "transformers>=4.56", "accelerate", "peft", "sentence-transformers>=3")
# Kaggle ships torchao 0.10, which recent PEFT refuses to load next to LoRA; we don't use it.
subprocess.run([sys.executable, "-m", "pip", "uninstall", "-y", "-q", "torchao"], check=False)
B = find_bundle()
sys.path.insert(0, str(B))

from harness import agent, tools  # noqa: E402
from harness.retrieval import Search, tokens  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402

tests = [json.loads(l) for l in (B / "eval" / "testset_v1.jsonl").read_text().splitlines() if l.strip()]
if CONFIG.get("ids"):
    tests = [t for t in tests if t["id"] in set(CONFIG["ids"])]
if LIMIT:
    tests = tests[:LIMIT]
log("bundle", B, "questions", len(tests), "GPUs", torch.cuda.device_count())

# ---------------------------------------------------------------- 1. strong retrieval (once)
search = Search()                     # the first project's index: cards + official passages, BM25
P = search.p
log("passages", len(P))
from sentence_transformers import CrossEncoder, SentenceTransformer  # noqa: E402

enc = SentenceTransformer(DENSE, device="cuda:0")
emb = enc.encode([f"{p['title']}: {p['text']}" for p in P], batch_size=64, normalize_embeddings=True,
                 show_progress_bar=False)
qemb = enc.encode([DENSE_QUERY + t["question"] for t in tests], batch_size=64, normalize_embeddings=True,
                  show_progress_bar=False)
try:
    rer = CrossEncoder(RERANK, max_length=512, device="cuda:0", model_kwargs={"torch_dtype": torch.float16})
except TypeError:  # older sentence-transformers without model_kwargs
    rer = CrossEncoder(RERANK, max_length=512, device="cuda:0")
    rer.model.half()
contexts = {}
for n, t in enumerate(tests):
    bm = search.bm25.get_scores(tokens(t["question"]))
    cand = list(dict.fromkeys([int(i) for i in np.argsort(-bm)[:CAND]] +
                              [int(i) for i in np.argsort(-(emb @ qemb[n]))[:CAND]]))
    scores = rer.predict([(t["question"], f"{P[i]['title']}. {P[i]['text'][:1500]}") for i in cand],
                         batch_size=32, show_progress_bar=False)
    top = [cand[i] for i in np.argsort(-np.asarray(scores))[:K]]
    contexts[t["id"]] = {"id": t["id"], "candidates": len(cand), "ids": [P[i]["id"] for i in top],
                         "scores": [round(float(s), 4) for s in sorted(scores, reverse=True)[:K]]}
with (OUT / "contexts.jsonl").open("w") as f:
    for t in tests:
        f.write(json.dumps(contexts[t["id"]]) + "\n")
BY_ID = {p["id"]: p for p in P}
del enc, rer, emb
torch.cuda.empty_cache()
log("retrieval done; example", tests[0]["id"], contexts[tests[0]["id"]]["ids"][:4])

# ---------------------------------------------------------------- 2. prompts, built from the first project's
SYSTEM_TOOLS = agent.system_prompt(True)


def must_replace(s: str, old: str, new: str) -> str:
    assert s.count(old) == 1, f"prompt text not found exactly once: {old[:60]!r}"
    return s.replace(old, new)


SYSTEM_CALC = SYSTEM_TOOLS
SYSTEM_CALC = must_replace(SYSTEM_CALC, 'You have two tools. Use exactly one tool call per reply, in this form:\n'
                                        '<tool>{"name": "search", "query": "short search query"}</tool>\n',
                           'You have one tool. Use exactly one tool call per reply, in this form:\n')
SYSTEM_CALC = must_replace(SYSTEM_CALC, "search looks up official SARS and Treasury material and topic notes. calc runs",
                           "calc runs")
SYSTEM_CALC = must_replace(SYSTEM_CALC, "- Search before answering anything about the law or figures. Never do",
                           "- Never do")
SYSTEM_RAG = must_replace(SYSTEM_CALC, "Rules:\n",
                          "Rules:\n"
                          "- The user's message starts with numbered sources retrieved from official SARS and Treasury "
                          "material and topic notes. Answer from these sources and cite them by number and section, "
                          "for example [2] s6(2).\n"
                          "- If the sources don't cover the question, say so rather than guess.\n")
(OUT / "prompts.json").write_text(json.dumps({"rag": SYSTEM_RAG, "calc": SYSTEM_CALC, "original": SYSTEM_TOOLS},
                                             indent=1))


def rag_user(t) -> str:
    lines = []
    for k, pid in enumerate(contexts[t["id"]]["ids"], 1):
        p = BY_ID[pid]
        src = f" (Sources: {p['refs']})" if p.get("refs") else ""
        lines.append(f"[{k}] {p['title']}{src}: {p['text'][:CHARS]}")
    return "Sources:\n" + "\n\n".join(lines) + "\n\nQuestion: " + t["question"]


NO_SEARCH = json.dumps({"error": "search is not available in this setup"})


def execute(call_text: str) -> str:
    try:
        call = json.loads(call_text)
    except json.JSONDecodeError as e:
        return json.dumps({"error": f"bad JSON: {e}"})
    if call.get("name") == "calc":
        return tools.call(str(call.get("fn")), call.get("args") or {})
    if call.get("name") == "search":
        return NO_SEARCH
    return json.dumps({"error": "unknown tool"})


def run_batch(system: str, users: list[str], generate_batch, max_steps: int = agent.MAX_STEPS) -> list[dict]:
    """The first project's loop (agent.run_batch) with a given system prompt and the calculator as the only tool."""
    convs = [[{"role": "system", "content": system}, {"role": "user", "content": u}] for u in users]
    done = [None] * len(users)
    calls = [[] for _ in users]
    for step in range(max_steps):
        active = [i for i, d in enumerate(done) if d is None]
        if not active:
            break
        replies = generate_batch([convs[i] for i in active])
        for i, reply in zip(active, replies):
            convs[i].append({"role": "assistant", "content": reply})
            m = agent.TOOL_RE.search(agent.THINK_RE.sub("", reply))
            if m and "<answer>" not in reply and step < max_steps - 1:
                result = execute(m.group(1))
                calls[i].append({"call": m.group(1), "result": result[:2000]})
                note = agent.LAST_STEP if step == max_steps - 2 else ""
                convs[i].append({"role": "user", "content": f"<result>{result}</result>{note}"})
            else:
                done[i] = agent.final_answer(reply)
    for i, d in enumerate(done):
        if d is None:
            done[i] = agent.final_answer(convs[i][-1]["content"]) if convs[i][-1]["role"] == "assistant" else ""
    return [{"answer": done[i], "tool_calls": calls[i]} for i in range(len(users))]


# ---------------------------------------------------------------- 3. models and generation (as the first project)
from concurrent.futures import ThreadPoolExecutor  # noqa: E402
from transformers import AutoModelForCausalLM, AutoTokenizer  # noqa: E402

tok = AutoTokenizer.from_pretrained(BASE_MODEL)
tok.padding_side = "left"
if tok.pad_token is None:
    tok.pad_token = tok.eos_token
MAXLEN = CONFIG.get("max_prompt_tokens", 16000)   # the first project cut prompts at 7,000 tokens from the end
STATS = {"prompts": 0, "truncated": 0, "longest": 0, "oom_splits": 0, "lost_to_memory": 0, "lost_lengths": []}
LOST = set()      # first user message of every conversation lost to memory


def render(msgs):
    return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)


def load(which: str, split: bool = SPLIT):
    models = []
    places = ["auto"] if split and torch.cuda.device_count() > 1 else [{"": d} for d in range(min(2, torch.cuda.device_count()))]
    for place in places:
        m = AutoModelForCausalLM.from_pretrained(BASE_MODEL, dtype=torch.float16, device_map=place)
        if which == "ft":
            from peft import PeftModel
            m = PeftModel.from_pretrained(m, ADAPTER).merge_and_unload()
        models.append(m.eval())
    for m in models:          # warm up one at a time before running copies in parallel threads
        e = tok(["Hello"], return_tensors="pt").to(m.device)
        with torch.no_grad():
            m.generate(**e, max_new_tokens=4, do_sample=False, pad_token_id=tok.pad_token_id)
    return models


def make_generate(models):
    def gen_chunk(args):
        mdl, convs, max_new = args
        try:
            return gen_once(mdl, convs, max_new)
        except torch.OutOfMemoryError:
            pass
        # Recover OUTSIDE the except block. Inside it, the exception's traceback keeps every tensor of the failed
        # attempt alive, so retries there run with that memory still taken and fail in a cascade (the first
        # project's code did this, which is where its empty answers came from).
        gc.collect()
        torch.cuda.empty_cache()
        if len(convs) == 1:
            STATS["lost_to_memory"] += 1
            STATS["lost_lengths"].append(len(tok(render(convs[0]), add_special_tokens=False)["input_ids"]))
            LOST.add(convs[0][1]["content"])
            return [""]
        STATS["oom_splits"] += 1
        h = len(convs) // 2
        return gen_chunk((mdl, convs[:h], max_new)) + gen_chunk((mdl, convs[h:], max_new))

    def gen_once(mdl, convs, max_new):
        if True:
            texts = [render(c) for c in convs]
            lens = [len(x) for x in tok(texts, add_special_tokens=False)["input_ids"]]
            STATS["prompts"] += len(lens)
            STATS["truncated"] += sum(n > MAXLEN for n in lens)
            STATS["longest"] = max(STATS["longest"], *lens)
            enc = tok(texts, return_tensors="pt", padding=True, truncation=True, max_length=MAXLEN).to(mdl.device)
            with torch.no_grad():
                g = mdl.generate(**enc, max_new_tokens=max_new, do_sample=False, temperature=None, top_p=None,
                                 top_k=None, stop_strings=["</tool>", "</answer>"], tokenizer=tok,
                                 pad_token_id=tok.pad_token_id)
            return [tok.decode(r, skip_special_tokens=True).strip() for r in g[:, enc["input_ids"].shape[1]:]]

    def generate_batch(convs, bs=CONFIG.get("batch_size", 8), max_new=700, budget=CONFIG.get("token_budget", 20000)):
        # Batches are capped by total tokens (prompt + new tokens), not only by count: 8 long prompts at once is
        # what ran out of memory. Short prompts still go 8 at a time, long ones in smaller batches.
        n_tok = [len(x) for x in tok([render(c) for c in convs], add_special_tokens=False)["input_ids"]]
        order = sorted(range(len(convs)), key=lambda i: n_tok[i])
        chunks, cur, cur_max = [], [], 0
        for i in order:
            longest = max(cur_max, n_tok[i] + max_new)
            if cur and (len(cur) + 1 > bs or (len(cur) + 1) * longest > budget):
                chunks.append(cur)
                cur, longest = [], n_tok[i] + max_new
            cur.append(i)
            cur_max = longest
        if cur:
            chunks.append(cur)
        STATS["batches"] = STATS.get("batches", 0) + len(chunks)
        srt_chunks = [[convs[i] for i in c] for c in chunks]
        order = [i for c in chunks for i in c]
        with ThreadPoolExecutor(len(models)) as ex:
            parts = list(ex.map(gen_chunk, [(models[k % len(models)], c, max_new) for k, c in enumerate(srt_chunks)]))
        flat = [x for p in parts for x in p]
        out = [None] * len(convs)
        for k, i in enumerate(order):
            out[i] = flat[k]
        return out

    return generate_batch


loaded, models = None, None
for which, mode in RUNS:
    if loaded != which:
        models = None
        gc.collect()
        torch.cuda.empty_cache()
        models = load(which)
        loaded = which
        log("loaded", which, BASE_MODEL, ADAPTER if which == "ft" else "", "copies", len(models))
    STATS.update(prompts=0, truncated=0, longest=0, oom_splits=0, lost_to_memory=0, lost_lengths=[], batches=0)
    t1 = time.time()
    def run_mode(subset, mdls):
        if mode == "agentic":
            return agent.run_batch([t["question"] for t in subset], make_generate(mdls), search, with_tools=True)
        system = SYSTEM_RAG if mode == "rag" else SYSTEM_CALC
        return run_batch(system, [rag_user(t) if mode == "rag" else t["question"] for t in subset], make_generate(mdls))

    LOST.clear()
    res = run_mode(tests, models)
    first_user = [t["question"] if mode != "rag" else rag_user(t) for t in tests]
    lost_idx = [k for k, u in enumerate(first_user) if u in LOST]
    retried = set()
    if lost_idx:
        # Rerun the lost questions from the start on one model copy spread across both GPUs (about twice the room).
        log(which, mode, "first pass", dict(STATS), "-> rerunning", len(lost_idx), "lost questions on both GPUs")
        models = None
        gc.collect()
        torch.cuda.empty_cache()
        big = load(which, split=True)
        STATS.update(prompts=0, truncated=0, longest=0, oom_splits=0, lost_to_memory=0, lost_lengths=[], batches=0)
        LOST.clear()
        sub = run_mode([tests[k] for k in lost_idx], [big])
        for k, r in zip(lost_idx, sub):
            res[k] = r
            retried.add(k)
        big = None
        gc.collect()
        torch.cuda.empty_cache()
        loaded = None              # reload the usual two copies for the next setup
    path = OUT / f"{TAGS[which]}__{mode}.jsonl"
    with path.open("w") as f:
        for k, (t, r) in enumerate(zip(tests, res)):
            row = {"id": t["id"], "answer": r["answer"], "tool_calls": r["tool_calls"]}
            if k in retried:
                row["memory_retry"] = True
            if mode == "rag":
                row["context_ids"] = contexts[t["id"]]["ids"]
            f.write(json.dumps(row) + "\n")
    log(which, mode, "done in", round((time.time() - t1) / 60, 1), "min ->", path.name, "prompt tokens", STATS)
    log("sample:", res[0]["answer"][:300].replace("\n", " "))
log("all runs done")
