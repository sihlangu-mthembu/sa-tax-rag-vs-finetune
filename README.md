# SA Tax: RAG vs fine-tuning

Does a well-built retrieval (RAG) system on an unchanged small model match a fine-tuned one? This project tests
that on the same model (Qwen3.5-4B), the same frozen 338-question South African tax test and the same knowledge
base as [sa-tax-assistant](https://github.com/sihlangu-mthembu/sa-tax-assistant), where fine-tuning took the model
from 52.7% to 78.4%. It also measures what that project did not: **hallucination, refusals and guessing**.

**Status:** design fixed in advance ([DESIGN.md](DESIGN.md)); runs in progress.

Research and education only, not tax advice. Built with AI assistance (Claude).
