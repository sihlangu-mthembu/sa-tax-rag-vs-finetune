# SA Tax: RAG vs fine-tuning

A reviewer of [sa-tax-assistant](https://github.com/sihlangu-mthembu/sa-tax-assistant) asked why it fine-tuned a
small model instead of using retrieval (RAG). That project reported fine-tuning Qwen3.5-4B from 52.7% to 78.4% on a
frozen 338-question South African tax test. This repo sets up a fair test of RAG against that fine-tune, on the
same model, test and knowledge base.

## Finding

**Most of the published fine-tuning gain was a bug, not the fine-tune.** 111 of the 338 baseline answers were
empty: long prompts ran out of GPU memory, and a retry bug turned those into blank answers scored as wrong.

- Published gap: **25.7 points**. Of that, **20.0 points** come from the 111 blank answers.
- On the 227 questions the baseline did answer: 78.4% vs 87.0%, a gap of **8.6 points**.

Fine-tuning still helps, but by far less than reported. Details, caveats and the tested fix:
[RESULTS.md](RESULTS.md).

## Status

Paused before the full comparison. The design was fixed in advance ([DESIGN.md](DESIGN.md), including a dated
Deviations section), and the strong-RAG pipeline, scorer and workflows are built and tested. RESULTS.md lists the
three steps to finish. **Picking this up? Start with [HANDOFF.md](HANDOFF.md).**

## Layout

| Path | What |
|---|---|
| `DESIGN.md` | The pre-registered design: seven setups, strong-RAG recipe, metrics, comparisons, predictions |
| `RESULTS.md` | What has been found and how to finish |
| `kaggle/ragcmp/run.py` | Kaggle kernel: strong retrieval, then each setup's answers |
| `eval/` | Scoring (correctness as before, plus hallucination, refusals, guessing) and comparison tables |
| `runs/smoke*` | Smoke-test outputs before and after the memory fix |

Research and education only, not tax advice. Built with AI assistance (Claude). MIT licence.
