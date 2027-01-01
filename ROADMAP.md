# Roadmap — low-cost context compression

## Competitive landscape (ideas only — not copies)

Surveyed for inspiration while keeping **contextpress** on its niche:
deterministic Tier‑1 NLP for chat / RAG / agent **message histories**, with optional Tier‑2 LLM.

| Package | Approach | Cost posture | Takeaway for us |
|---------|----------|--------------|-----------------|
| **headroom-ai** | Content-type routers (JSON, logs, code, tool I/O); proxy/MCP/agent wrap; optional ML | Local-first, heavy surface area | Idea: **structure-aware compaction of payloads inside turns** — without proxy/MCP |
| **selective-context** | Self-information via GPT‑2 / spaCy | Needs small LM at runtime | Skip — conflicts with offline / no-GPU Tier‑1 |
| **context-compressor** | BERT / BART / T5 strategies | Heavy transformers | Skip — not low-cost |
| **llm-token-optimizer** | Prompt strip + **USD cost estimates** + budgets | Lightweight | Idea: **make savings measurable in $**, not only tokens |
| **contpress** (`pip install contpress`) | Full preflight toolkit (cache, CLI, compact JSON, pruning) | Mixed; optional LLMLingua | Different product. We stay a **conversation pipeline**, not a prompt OS. Name collision: we are **`contextpress`** |

### What we already win at

- Multi-stage deterministic pipeline with invariants (system protection, recency/budget rules)
- Profiles: `chat` / `rag_doc` / `agent`
- Observability: preview, compare_presets, recommend_preset, stats, fixtures
- Optional Tier‑2 without forcing LLM for Tier‑1
- Structure compaction (JSON minify, whitespace/log cleanup) and approximate USD cost estimates — shipped in 0.6.x

### Explicit non-goals (near term)

- OpenAI-compatible proxy / MCP server
- Semantic / embedding caches
- Local GPT‑2 / BERT / LLMLingua as required path
- Cloning another project's API surface

## 0.6.x — shipped (stable for Tier 1)

The 0.6 line is **stable for Tier 1**. Remaining work is **stabilization** (contracts, docs, release hygiene, fidelity reporting) — not a new 0.6.2-style feature plan.

| Version | What shipped |
|---------|----------------|
| **0.6.0** | `structure` stage + `estimate_cost()` |
| **0.6.1** | Estimated USD on `CompressionStats` / reports |
| **0.6.2** | Agent-oriented fixtures; `summary()` report |
| **0.6.3** | LangChain compress round-trip; `output_tokens` on cost stats |
| **0.6.4** | OpenAI `tool_calls` / `role=tool` round-trip, JSON minify, budget pair integrity |
| **0.6.5** | Minify JSON inside markdown code fences |
| **0.6.6** | Protect tool/JSON payloads from recency, repetition, and resolution |
| **0.6.7** | Anthropic `tool_use` / `tool_result` content blocks |
| **0.6.8** | Gemini `functionCall` / `functionResponse` parts |
| **0.6.9** | Internal refactor: jsonutil, clone_turn in stages |
| **0.6.10** | `trim`; `lexical` / `abbrev` / `alias` + expanded filler on chat/agent `low` |
| **0.6.11** | Opt-in `contractions` / `wordy_phrases` + `number_normalize` |
| **0.6.12** | Explicit `allow_equal_tokens` for contractions |
| **0.6.13** | `medium` drops `trim` (keep on `high`); `compare_cache_tradeoff()` |
| **0.6.14** | Fidelity tables: save vs fact-loss (medium ≠ high) |

## 0.7.x — long prose

0.7.0–0.7.2 were faster calls and better timing. From 0.7.3 the series is long-prose measurement and `rag_doc` fidelity.

| Version | Focus |
|---------|--------|
| **0.7.0** | Lexical unigram hash matcher; ``elapsed_ms`` / ``elapsed_ms_by_stage``; lazy NLTK/Sumy import |
| **0.7.1** | Faster alias candidate scan; cached bundled rewrite plans; per-run token-count reuse for stage stats |
| **0.7.2** | Cached Sumy components in recency; precompiled alias turn patterns; ``tokens_per_second`` on stats |
| **0.7.3** | `rag_doc` `medium`/`high` sentence-rank a pasted turn over 1,500 tokens. Monolith 8k `medium` **6.1% → 57.2%** save, anchor **100%**. Chunked 8k `medium` median stays **10.4%**. |
| **0.7.4** | `rag_doc` keeps the question and the section it points at. Chunked 8k `high` anchor **69.5% → 95.5%**, save **62.8%**. Questions intact **204/204**. |
| **0.7.5** | Pin critical spans dropped on `rag_doc` `medium`/`high` (`Kept figures: …`, max 40). Chunked 8k `high` numbers **49.2% → 95.6%**; 20k **42.0% → 94.1%**. Save/anchor gates hold. |
| **0.7.6** | Pin two-word names on a separate line (`Kept names: …`, max 40). Chunked 8k `high` names **44.7% → 89.6%**; 20k **33.3% → 73.2%**. Figure cap stays 40. |
| **0.7.7** | Numbers, decimals, and ISO dates pin up to **120**. URLs, paths, and ids stay at **40**. Monolith 20k `high` numbers **84% → 100%**, save **98.0%**. Names stay at the 0.7.6 caps. |
| **0.7.8** | Name cap **40 → 160**. Monolith 20k `high` names **45.8% → 90.2%** (save **97.2%**). Chunked 20k `high` names **73.2% → 100%**. |
| **0.7.9** | Docs only. Start chats on `low`, a pasted chapter on `medium`, `high` when the prompt has to be small. Default stays `medium`. |
| **0.7.10** | Name cap **160 → 240**. Overflow keeps the names whose sentence is closest to the question. |
| **0.7.11** | No compressor change. Long-prose rerun: pasted 20k `high` names **90.2% → 100%**, save **97.1%**. |
| **0.7.12** | `rag_doc` repetition keeps the section the question points at. Chunked 8k `high` anchor **95.2% → 98.7%**, save **61.3%**. |
| **0.7.13** | `rag_doc` trim keeps the next section when the asked sentence is split. Chunked 8k `high` anchor **98.7% → 100%**, save **57.5%**. |
| **0.7.14** | Pins count toward `token_budget`. Preview matches compress. Budget keeps the pin turn, then shortens pin lines from the end. |
| **0.7.15** | Budget acts only on pin lines the pipeline wrote. Republished the 222-item report. Closes 0.7.x. |

## 0.8.x — chat facts

The library default for chat is `low`. Chat `medium` and `high` stay available.

| Version | Focus |
|---------|--------|
| **0.8.0** | `ContextManager(type="chat")` defaults to `low`. `rag_doc` and `agent` stay on `medium`. Chat `low` keeps about **5.9%** save and **1.6%** fact loss. |
| **0.8.1** | Stop pinning sentence-start pairs such as `The Thing` and `As Mars`. Chunked 8k `high` save **57.5% → 57.7%**. Names stay **100%**. |
| **0.8.2** | Long-prose study checks that the asked sentence is still one span. Filler no longer breaks `well-known`. Sentence kept **100%** at 8k, **80%** at 20k. |
| **0.8.3** | `rag_doc` filler keeps `so`. Asked sentence kept **80% → 100%** at 20k. |

Do not raise the name or number caps again.

Stay classical-NLP-first; keep optional LLM extras optional.

## 0.7.5 — long prose, shipped

**0.7.5 shipped.** 0.7.4 had already landed. On `rag_doc`, the last user turn is not rewritten, and `high` keeps the section whose best sentence matches the question. Chunked 8k `high` anchor retention is **95.5%** at **62.8%** mean save. 0.7.5 must not drop that anchor retention. Passage numbers on chunked `high` are still **49.2%** at 8k and **42.0%** at 20k. Monolith `high` still keeps **0.4%** of passage numbers at 20k. Pin figures dropped inside a long turn and by trim.

The chat fidelity study (222 items) is the wrong headline for documents.
[`benchmarks/LONGFORM.md`](benchmarks/LONGFORM.md) is the baseline 0.7.4 and
0.7.5 have to beat. Profile is `rag_doc`. Same machine, same script
(`python -m benchmarks.run_longform`).

Measured on 12 public-domain / CC BY-SA works after 0.7.4 (204 compressions):

| Job | What happened |
|-----|----------------|
| **Monolith `low`** | Still filler. **6.1%** mean save at 8k, numbers **100%**. Gutenberg **8.8%**, Wikipedia **0.6%**. |
| **Monolith `medium`** | **57.2%** mean save at 8k, anchor words **100%**, passage numbers **26.7%**. |
| **Monolith `high`** | **99.1%** mean save at 20k, anchor **94.3%**, passage numbers **0.4%**. |
| **Chunked `medium`** | Median save **5.8% / 10.4% / 12.4%** at 2k / 8k / 20k. |
| **Chunked `high`** | Mean save **38.6% → 62.8% → 80.2%**. Anchor retention **99.4% / 95.5% / 96.7%**. Passage numbers **54.4% / 49.2% / 42.0%**. |
| **Contracts** | System turn **204/204**. Question turn **204/204**. |

### 0.7.5 — Pin figures that a lossy document preset would drop

**Problem.** After 0.7.4 the asked section should survive, and the rest of a
`high` cut should still be large. Whole-passage number retention on chunked
`high` is still the weak number: **49.2%** at 8k and **42.0%** at 20k, and
fiction at 8k `high` keeps about **18%**. A reviewer who says “high deletes
the document” is describing this row. Stuffing the dropped prose back would
erase the savings. Pinning the spans that the fidelity study already treats
as facts does not.

**Behavior.**

- `rag_doc` only, `medium` and `high` only.
- When a long-turn sentence cut, recency replacement, or trim drop discards
  text, scan that text for the same span classes as `benchmarks/info_fidelity.py`:
  URLs, emails, paths, versions / decimals / 3+ digit numbers, ISO dates.
- Spans that are no longer present anywhere in the output are appended once,
  in a single trailing line on the trim stub or on the summarized turn:
  `Kept figures: 1859; 3.14; https://…`. Cap at **40** spans per compression
  so a number-dense page cannot undo the cut. Order is first-seen.
- Wording around the number is not kept. The span is.
- New counter on `CompressionStats`: `pinned_fact_count` (0 when nothing was
  pinned), included in `to_dict()`. Chat runs stay at 0.

**Tests.**

- Chunked `high` fixture with `1859` only in a middle off-topic section:
  that section’s prose is gone, `1859` appears in the kept-figures line,
  `pinned_fact_count >= 1`.
- The same number already in the question or a kept head turn is not repeated.
- Cap: 50 distinct numbers in dropped turns produce at most 40 pins.
- `chat` compression of an existing fixture does not gain a kept-figures line.

**Release gate.**

- Chunked 8k `high` number retention: **from 49.2% to at least 80%**, mean
  save **at least 50%** (today 62.8%).
- Chunked 20k `high` number retention: **from 42.0% to at least 80%**, mean
  save **at least 45%** (today 80.2%).
- Anchor retention must stay at least **95.5%** at chunked 8k `high` and
  **96.7%** at chunked 20k `high`.
- Re-publish `benchmarks/LONGFORM.md` in the same commit as the tag. The
  222-item chat headline in the README stays, with a pointer at this study,
  until a later docs pass. Do not replace the chat numbers with these.

## 0.7.7 — more room for numbers

**Problem.** 0.7.5 and 0.7.6 share one cap of 40 across every critical span
except names. A pasted chapter drops more than 40 numbers, so later figures
never appear. After 0.7.6, monolith 20k `high` still keeps **84.0%** of
passage numbers. Numbers are short tokens. URLs are not, and they were
sharing that cap.

**Behavior.**

- `rag_doc` `medium` / `high` only. Same trigger as 0.7.5.
- Numbers, decimals, and ISO dates: cap **120**, first-seen.
- URLs, emails, paths, and identifiers: cap **40**, first-seen.
- One line, numbers then the other spans: `Kept figures: 1859; 3.14; https://…`.
- Names stay on `Kept names:` with their own cap of **40**.
- `pinned_fact_count` is figures plus names.

**Tests.**

- 50 dropped numbers are all pinned.
- 130 dropped numbers pin 120.
- 50 dropped URLs pin 40.
- The 0.7.6 name cap of 40 is unchanged.
- `chat` still has no kept-figures line.

**Release gate.** Re-run `python -m benchmarks.run_longform`.

- Monolith 20k `high` numbers: **84.0% → at least 92%**. Mean save **at least 95%**.
- Chunked 8k `high` numbers stay at least **94%**, mean save at least **55%**.
- Chunked 8k `high` names stay at least **80%** (0.7.6 was 89.6%). Anchor stays at least **95%**.

## 0.7.8 — raise the name cap, not the sort order

**Why reordering is the wrong cut.** The earlier sketch said: when a cap
fills, keep spans from the turn that best matches the question. After 0.7.7
that does not move the published table. Passage numbers are already **100%**
on chunked and monolith `high` at 8k and 20k, so ranking the number list
changes nothing. Name retention is pooled across every two-word name in the
passage, not only names in the asked section. Swapping which 40 names are
pinned leaves that percentage about where it is.

**Where the loss actually is.** On 20k `high`, five of ten works already sit
on the 40-name cap (Austen, Moby-Dick, Machiavelli, French Revolution, Roman
Empire). The other five pin fewer than 40 names and keep **100%**. Missing
names are **203** on chunked 20k and **410** on monolith 20k, almost all in
those five works. French Revolution alone has **235** names and keeps **47**
on a pasted chapter.

**Behavior.**

- `rag_doc` `medium` / `high` only. Same line: `Kept names: …`.
- Cap **160**, first-seen. Number cap stays **120**. Other spans stay **40**.
- A name already in the output is still not repeated.
- Chat and agent still do not pin.

160 covers every 20k work in this corpus except the tail of the French
Revolution page. Pinning every capitalized pair with no cap would spend the
savings on titles and sentence-start pairs the regex also calls names.

**Tests.**

- 50 dropped names are all pinned.
- 170 dropped names pin 160.
- `chat` still has no kept-names line.

**Release gate.**

- Monolith 20k `high` names: **45.8% → at least 80%**. Mean save **at least 95%**.
- Chunked 20k `high` names: **73.2% → at least 90%**. Mean save **at least 70%**.
- Chunked 8k `high` names stay at least **89%**, numbers **100%**, anchor at least **95%**.

### Explicitly not in 0.7.3–0.7.8

- No LLM-as-judge, no new model dependency, no required network in `pytest`.
- No change to chat/agent preset membership.
- No within-turn compression of tool JSON or code (the agent low path).
- No claim that `high` preserves answer quality. The gate is tokens, the
  anchor sentence, and pinned numeric spans.
