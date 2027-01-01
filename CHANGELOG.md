# Changelog

All notable changes to `contextpress` are recorded here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Narrative release notes (including **0.6.13**): [`RELEASES.md`](RELEASES.md).

## [0.8.3] - 2027-01-01

- **Filler** — on `rag_doc`, `so` is kept. In prose it intensifies the next word (`so gentle`) or opens a sentence the question may quote. Chat and agent still strip `so`.
- **Measured** — asked sentence kept **80% → 100%** at 20k. Anchor words stay **100%**. Pasted 8k `low` save **6.1% → 5.9%**. Pasted 8k `medium` save **55.7% → 55.6%**. Chunked 8k `high` save stays **57.7%**.

## [0.8.2] - 2026-12-27

- **Study** — the long-prose report now records whether the asked sentence is still one span, with any numbers inside it. Anchor-word retention can stay at 100% after that sentence is rewritten.
- **Filler** — a filler word is no longer stripped out of a hyphenated compound. `well-known` stays `well-known`.
- **Measured** — asked sentence kept is **100%** at 2k and 8k. At 20k it is **80%**: filler removes `so` from the Frankenstein and Tale of Two Cities anchors. Anchor words stay **100%**. Chunked 8k `high` save stays **57.7%**.

## [0.8.1] - 2026-12-26

- **Names** — a capitalized pair that appears only at the start of a sentence, and whose first word is a sentence opener, is not a name. `The Thing` and `As Mars` are not pinned. `Ada Lovelace` still is, including at the start of a sentence. The same rule is what the long-prose study counts.
- **Measured** — chunked 8k `high` save **57.5% → 57.7%**, names still **100%**, asked sentence still **100%**. Chunked 8k `low` names **96.6% → 97.0%**. Name and number caps are unchanged.

## [0.8.0] - 2026-12-25

- **Chat default** — `ContextManager(type="chat")` now defaults to `low`. `rag_doc` and `agent` still default to `medium`. Passing `compression="medium"` or `compression="high"` still works, and chat `medium` / `high` behavior is unchanged.
- **Docs** — the README, the preset guide, and `recommend_preset` say the chat default is `low`.
- **Study** — the 222-item study was not rerun. Chat `medium` and `high` did not change. The new default keeps the current chat `low` numbers: about **5.9%** save and **1.6%** fact loss.

## [0.7.15] - 2026-12-24

- **Fix** — 0.7.14 treated any turn containing `Kept names:` or `Kept figures:` as a pin turn, in every profile. Under a token budget it could cut a list or a question you wrote yourself. Budget now protects and shortens only the pin lines the pipeline appended.
- **Fix** — system truncation now counts the role prefix, so it no longer ends one token over the budget. A budget can still be exceeded when the protected turns alone are larger than it.
- **Study** — the 222-item report is republished. Overall critical-fact loss is `medium` **12.5%** (was 15.2%) and `high` **24.8%** (was 27.3%), from the `files` rows. Chat rows are unchanged.

## [0.7.14] - 2026-12-23

- **Budget** — on `rag_doc` `medium` / `high`, `Kept figures:` and `Kept names:` are applied before the budget stage, including on preview / dry-run. `tokens_after` matches compress, and `fits_budget` uses that count. Budget keeps the pin turn. If the thread is still over budget, pin lines are shortened from the end and a warning is emitted. Chat, agent, `low`, and calls with no `token_budget` are unchanged.
- **Study** — the long-prose scorer treats Gutenberg italics such as `_Chronicle_` as the word Chronicle. The 20k asked-sentence rows are **100%**. Chat save and fact-loss numbers in the 222-item study are unchanged.

## [0.7.13] - 2026-12-21

- **Trim** — on `rag_doc` `high`, if the section that best matches the question does not end a sentence, the next section is kept so the split sentence finishes. One following section only. Chat and agent are unchanged.
- **Measured** — chunked 8k `high` asked sentence **98.7% → 100%**, save **61.3% → 57.5%**, info loss **0.3% → 0%**, names **100%**, numbers **100%**. Pride and Prejudice at 8k chunked `high` asked sentence **84.6% → 100%**. The smaller token cut is the cost of keeping that sentence.

## [0.7.12] - 2026-12-15

- **Repetition** — on `rag_doc`, a duplicate no longer wins over the section the question points at. The last user turn and a turn whose best sentence scores at least 0.3 against it are kept. The other copy is dropped. If both copies match, neither is dropped. Chat and agent still keep the more recent turn.
- **Measured** — chunked 8k `high` anchor **95.2% → 98.7%**, save **61.2% → 61.3%**, names **100%**. Chunked 8k `low` anchor **96.4% → 100%**. The same `low` cell names **98.5% → 96.6%**, because `low` does not pin and the dropped copy can hold names the asked section does not.

## [0.7.11] - 2026-12-15

- **Measured** — re-ran the 12-work long-prose study on the 0.7.10 compressor. No stage change. Pasted 20k `high` names **90.2% → 100%**, save **97.2% → 97.1%**, info loss **7.0% → 0.4%**, anchor **95.7%**. Chunked 8k `high` stays names **100%**, numbers **100%**, anchor **95.2%**, save **61.2%**. Chunked 20k `high` stays names **100%**, save **78.9%**.
- **Report** — `benchmarks/LONGFORM.md` now says dropped figures and names are pinned back. The old line said they were still dropped.

## [0.7.10] - 2026-12-14

- **Pinned names** — on `rag_doc` `medium` / `high`, the `Kept names:` cap rises from **160** to **240**. That covers the 235-name page that still lost its tail at 160.
- **Overflow** — when more names than 240 were dropped, the line keeps the names whose sentence is closest to the last user turn (TF-IDF cosine). Ties stay first-seen. Under the cap, order stays first-seen. Number and URL caps are unchanged.

## [0.7.9] - 2026-12-13

- **Docs** — preset guide. Start chats on `low`. Start a pasted chapter on `medium`. Use `high` when the prompt has to be small. The default stays `medium`. No compressor change.

## [0.7.8] - 2026-10-10

- **Pinned names** — on `rag_doc` `medium` / `high`, the `Kept names:` cap rises from **40** to **160**. Order stays first-seen. Number and URL caps are unchanged. Chat and agent are unchanged.
- **Measured** — monolith 20k `high` names **45.8% → 90.2%**, save **97.2%**. Chunked 20k `high` names **73.2% → 100%**, save **78.9%**, info loss **18.6% → 0.3%**. Chunked 8k `high` names **100%**, numbers **100%**, anchor **95.2%**, save **61.2%**.
- **Why not a relevance sort** — passage numbers are already fully pinned, and the name score counts every name in the passage. Reordering the same 40 pins would not raise that score. The misses sit on five name-dense works that already fill the old cap.

## [0.7.7] - 2026-10-04

- **Figure pins** — on `rag_doc` `medium` / `high`, dropped numbers, decimals, and ISO dates pin up to **120**. URLs, emails, paths, and identifiers stay capped at **40**. One `Kept figures:` line, numbers first. The name line from 0.7.6 stays capped at **40**. Chat and agent are unchanged.
- **Measured** — monolith 20k `high` passage numbers **84.0% → 100%**, mean save **98.0%**. Chunked 8k `high`: numbers **100%**, names **89.6%**, save **61.4%**, anchor **95.2%**. Chunked 20k `high`: numbers **100%**, names **73.2%**, save **79.3%**.

## [0.7.6] - 2026-09-30

- **Pinned names** — on `rag_doc` `medium` and `high`, two-word names dropped by trim, recency, or a long-turn sentence cut are listed once on the same turn as the figure line (`Kept names: Ada Lovelace; …`, max **40**). A newline does not join the words. Names already in the output are not repeated. The figure cap stays **40**. Chat and agent are unchanged.
- **Measured** — chunked 8k `high` names **44.7% → 89.6%**, save **61.5%**, numbers **95.6%**, anchor **95.2%**. Chunked 20k `high` names **33.3% → 73.2%**, save **79.3%**. Monolith 20k `high` names **2.1% → 45.8%**. Passage numbers are unchanged from 0.7.5.

## [0.7.5] - 2026-09-29

- **Pinned figures** — on `rag_doc` `medium` and `high`, critical spans dropped by trim, recency, or long-turn sentence cuts are appended once on the trim stub or a compressed turn (`Kept figures: …`, max **40** spans). Same span classes as the fidelity benchmark (URLs, paths, 3+ digit numbers, dates, ids). Chat and agent runs are unchanged.
- **Stats** — ``CompressionStats.pinned_fact_count`` (also in ``to_dict()``).
- **Measured** — long-prose chunked 8k `high`: mean save **62.4%**, anchor **95.2%**, passage numbers **95.6%** (was **49.2%**). Chunked 20k `high`: save **80.0%**, anchor **96.3%**, numbers **94.1%** (was **42.0%**). Questions intact **204/204**.

## [0.7.4] - 2026-09-27

- **Question** — on `rag_doc`, filler does not rewrite the last user turn. A question that quotes `very` or `quite` stays byte-identical. Chat and agent filler are unchanged.
- **Trim** — on `rag_doc` `high`, a middle section is kept when its best sentence scores at least 0.3 against the question. Head, tail, and chat trim are unchanged. Whole-turn similarity at 0.3 matches most literary sections, so the check is the best sentence inside the section.
- **Measured** — long-prose questions intact **204/204** (was 186/204). Chunked 8k `high`: mean save **62.8%** (was 67.1%), anchor words **95.5%** (was 69.5%). Chunked 20k `high`: mean save **80.2%** (was 85.3%), anchor words **96.7%** (was 43.9%). Passage numbers outside the kept section are still dropped.

## [0.7.3] - 2026-09-27

- **Long passages** — on `rag_doc` `medium` and `high`, a turn longer than 1,500 tokens that is not the last user turn is reduced to sentences matching the question (TF-IDF cosine ≥ 0.3) plus a lead. `medium` also fills to about one third of the sentences. `high` keeps a two-sentence lead. `low`, `chat`, and `agent` are unchanged. Turns at or under 1,500 tokens stay on the previous recency path, so chunked sections are not sentence-ranked.
- **Measured** — pasted 8k prose: `medium` mean save **57.2%** with **100%** anchor-word retention (was 6.1% when `medium` could not see a one-turn paste). Pasted 20k `high`: **99.1%** save, **94.3%** anchor retention. Chunked 8k `medium` median stays **10.4%**. Passage numbers outside the kept sentences are not pinned yet (monolith 20k `high` keeps **0.4%**).

## [0.7.2] - 2026-09-23

- **Performance** — recency reuses cached Sumy tokenizer and LSA summarizer components, eliminating repeated Punkt/NLTK re-initialization on summarized turns (drops `_summarize_text` from ~40ms to ~0.8ms). Alias precompiles turn replacement regex patterns and uses faster word-surface scanning. Punctuation cleanup regexes in filler are precompiled at module level.
- **Observability** — ``CompressionStats.tokens_per_second`` reports end-to-end compression throughput (also included in ``to_dict()``).
- **Correctness & Tests** — Added immutability regression tests for input messages (AUDIT T1) and comprehensive tests for 0.7.2 optimizations and metrics.

## [0.7.1] - 2026-09-22

- **Performance** — alias candidate scanning fuses repeated lowercase,
  stop-word, and name checks while preserving the accepted phrase set.
- **Warm calls** — immutable bundled lexical rewrite plans are cached by
  dictionary and tokenizer encoding instead of rebuilt on every compression.
- **Stats overhead** — per-run token counting reuses exact counts for unchanged
  cloned turns across stages. The 222-item / 888-compression benchmark fell from
  **216s to 39s** on the same machine; median `low` latency fell from ~280ms to
  ~34ms. Compression presets and intended output behavior are unchanged.

## [0.7.0] - 2026-09-17

- **Performance** — lexical unigrams (~20k) use a hash lookup instead of one giant
  regex (the measured hot path: ~200 ms per few-KB turn). Multi-word dicts
  (contractions, wordy phrases) still use a small regex. NLTK download/bootstrap
  runs only when ``resolution`` needs it; Sumy imports only when recency
  summarizes.
- **Stats** — ``CompressionStats.elapsed_ms`` and ``elapsed_ms_by_stage``
  (also in ``to_dict()`` / ``summary()``). Per-stage token deltas reuse one
  tiktoken encoding and one running count.
- **Docs** — README / PyPI page: 0.7.0 status, absolute GitHub links (relative
  paths 404 on PyPI), author metadata.

## [0.6.14] - 2026-09-16

- **Docs** — README and fidelity report publish current measured token-save vs
  critical-fact loss after ``medium`` dropped ``trim`` (0.6.13): ``low`` ~6% /
  ~2% fact loss; ``medium`` ~23% / ~15%; ``high`` ~48% / ~27%; plus per-type
  (chat / rag_doc / agent) tables.

## [0.6.13] - 2026-09-14

- **``medium`` no longer runs ``trim``** — wording stages + recency only, so
  mid-thread turns stay (facts in the middle are not deleted). ``trim`` remains
  on ``high``, or via ``stages=["trim", ...]``.
- **Prompt caching** — README notes that re-compressing a full history can
  bust exact-prefix caches (possible net cost increase).
  ``compare_cache_tradeoff()`` compares cached-raw vs compressed-uncached
  effective input tokens.

## [0.6.12] - 2026-08-31

- **Polish** — ``LexicalCompression`` takes explicit ``allow_equal_tokens``
  (pipeline sets it for ``contractions``); drop filename-based inference.
- ``text_rewrite`` docstring lists ``number_normalize`` among shared callers.

## [0.6.11] - 2026-08-29

- **Lexical reuse** — ``LexicalCompression`` accepts ``dict_name`` /
  ``dict_path`` and matches multi-word keys longest-first (shared path for
  synonyms, contractions, and wordy phrases).
- **Contractions** (opt-in) — ``stages=["contractions"]``; frozen
  ``do not`` → ``don't`` dictionaries per encoding
  (``scripts/build_contractions_dict.py``). Not in low/medium/high yet.
- **Wordy phrases** (opt-in) — ``stages=["wordy_phrases"]``; hand list
  (``in order to`` → ``to``, …). Rebuild:
  ``python scripts/build_wordy_phrases_dict.py``.
- **Number normalize** (opt-in) — ``stages=["number_normalize"]`` converts
  multi-word number phrases to digits (``twenty three`` → ``23``); single
  number words untouched.

## [0.6.10] - 2026-08-28

- **Trim stage** — long chats can drop the *middle* of the thread and keep the
  opening plus the last three non-system turns (tool pairs in the gap stay).
  On ``medium`` / ``high`` (not ``low``). Also via ``stages=["trim", ...]``.
- **Lexical stage** — whole-word, case-preserving synonym swaps from a frozen
  tiktoken-encoding dictionary (``utilisation`` → ``use``). On chat/agent
  ``low`` / ``medium`` / ``high``; off for ``rag_doc``. Skips JSON and tool
  turns. Keeps a swap only when the turn's token count falls. Rebuild:
  ``python scripts/build_lexical_dict.py``.
- **Filler** — expanded empty hedges and spoken disfluencies (``to be honest``,
  ``um``, ``due to the fact that``, …); JSON / tool turns are left unmodified.
- **Abbrev stage** — ~300 common long-form → shorter form when BPE shrinks
  (``due to the fact that`` → ``because``, ``in order to`` → ``to``).
  Chat/agent presets.
- **Alias stage** — phrases repeating 3+ times become ``Phrase (ABBR)`` then
  ``ABBR`` for the rest of the chat. Chat/agent presets.
- Example: ``examples/low_abbrev_alias.py``.

## [0.6.9] - 2026-08-25

- **Refactor (no intended behavior change)** — shared JSON helpers in
  ``contextpress.jsonutil``; ``clone_turn`` / ``clone_conversation`` live on the
  models module and are used by Tier 1 stages (AUDIT R4).
- Tool-field minify is split into small helpers; pipeline contract refers to
  recency/budget by name (not stale stage numbers).

## [0.6.8] - 2026-08-24

- **Gemini function calling** — ``parts`` with ``functionCall`` / ``functionResponse``
  (and snake_case aliases) round-trip; ``role: model`` maps internally to assistant
  and is restored on output. ``thought_signature`` on the original part is preserved.
- JSON **strings** in ``args`` / ``arguments`` / ``response`` are minified; objects
  stay objects.
- Budget treats a user turn of only ``functionResponse`` parts as the match for the
  preceding ``model``/assistant ``functionCall`` ids (same pair integrity as OpenAI
  ``role=tool`` and Anthropic ``tool_result``).
- Example: `examples/gemini_tools_compress.py`.

## [0.6.7] - 2026-08-22

- **Anthropic tool blocks** — ``tool_use`` / ``tool_result`` content lists round-trip;
  JSON strings in ``tool_result`` (and string ``tool_use.input``) are minified.
- Budget treats a user turn of only ``tool_result`` blocks as the match for the
  preceding assistant ``tool_use`` ids (same pair integrity as OpenAI ``role=tool``).
- Example: `examples/anthropic_tools_compress.py`.

## [0.6.6] - 2026-08-19

- **Protect structured payloads in later stages** — recency no longer LSA-summarizes
  JSON blobs, `` ```json `` fences, or tool turns; repetition will not drop an
  assistant ``tool_calls`` turn (which would orphan ``role=tool`` results);
  resolution will not collapse a thread that still contains tool/JSON turns.
- Chat resolution without tools is unchanged.

## [0.6.5] - 2026-08-19

- **Fenced JSON** — the ``structure`` stage minifies JSON inside markdown code fences
  (`` ```json ``, `` ```JSON ``, unlabeled `` ``` ``) when the body parses as JSON.
  Other languages and invalid JSON are left unchanged.
- Fixture: `tests/fixtures/chats/13_rag_fenced_json.json`.
- Example: `examples/fenced_json_compress.py`.

## [0.6.4] - 2026-08-18

- **OpenAI tool messages** — ``role: tool`` / ``function`` are valid; ``tool_calls``,
  ``tool_call_id``, and ``name`` round-trip on dict messages.
- Structure minifies JSON in ``tool_calls[].function.arguments`` and tool-result content.
- Filler never drops empty assistant turns that only carry ``tool_calls``.
- Budget removes an assistant ``tool_calls`` turn together with matching ``role=tool``
  results (no orphan tool messages).
- Example: `examples/openai_tools_compress.py`.

## [0.6.3] - 2026-08-12

- **LangChain round-trip** — ``compress()`` maps remaining turns back onto their original
  message objects (not list index), so dropped turns no longer remap roles/content.
- **``output_tokens`` on cost stats** — ``attach_cost(output_tokens=...)``,
  ``compress(..., output_tokens=...)``, and ``ContextManager(cost_output_tokens=...)``
  add assumed completion USD; ``summary()`` prints output + total when set.
- Example: `examples/langchain_roundtrip.py`.

## [0.6.2] - 2026-07-27

- **Agent-oriented fixtures** — three offline agent threads under `tests/fixtures/chats/`
  (large tool JSON, repeated log lines, mixed tool call/result trace).
- **`CompressionStats.summary()`** / **`CompressionResult.summary()`** — one-line human-readable
  savings report (tokens, stages, optional USD when ``cost_provider`` is set).
- Example: `examples/agent_json_compress.py`.

## [0.6.1] - 2026-07-26

- **USD on stats** — ``CompressionStats.attach_cost()`` and optional ``cost_provider`` on
  ``ContextManager`` / ``compress()`` fill ``estimated_input_cost_*_usd`` and
  ``estimated_cost_saved_usd`` (included in ``to_dict()``).
- Opt-in only: without ``cost_provider``, cost fields stay ``None``.

## [0.6.0] - 2026-07-26

- **`structure` stage** — early Tier 1 compaction: JSON minify, whitespace tighten, consecutive log-line dedupe (stdlib only).
- **`estimate_cost()`** — approximate USD cost from token counts + bundled provider pricing.
- Presets (low/medium/high) include ``structure``; agent profile uses higher structure aggressiveness.
- [`ROADMAP.md`](ROADMAP.md) — competitive landscape (ideas only) and 0.6.x plan.
- Example: `examples/structure_and_cost.py`.

## [0.5.8] - 2026-07-26

- **Stabilization Phase 4** — fixture-driven fixes:
  - Filler stage cleans orphan commas / leading punctuation after removals.
  - User turns are never dropped when filler removal would empty them.
  - ``compress(None)`` / ``normalize_messages(None)`` raise ``TypeError``.
  - Regression tests for rag_doc (no resolution), resolution fixture, extra dict keys, batch immutability.

## [0.5.7] - 2026-07-26

- **Stabilization Phase 3** — offline chat fixtures under `tests/fixtures/chats/` (8 synthetic threads).
- Fixture smoke tests: compress, input immutability, preview, ``recommend_preset``.
- Documents AUDIT C3 (filler ack vs resolution) with a dedicated fixture.

## [0.5.6] - 2026-07-26

- **Stabilization Phase 2** — low-risk refactors (see [`AUDIT.md`](AUDIT.md)):
  - Shared ``tfidf_cosine`` / ``tfidf_similarity_matrix`` in ``contextpress.text_sim``.
  - ``BudgetStrategy`` uses ``stats.get_encoding`` / ``count_turn_tokens``.
  - NLTK bootstrap drops unused ``stopwords``; warning text fixed.
  - Behavior contract clarifies budget may truncate system as last resort.
  - LLM deduplicate failures now emit a warning (invariant 9).

## [0.5.5] - 2026-07-26

- **Stabilization Phase 1** — codebase audit and prioritized backlog in [`AUDIT.md`](AUDIT.md).
- No runtime API changes; prep for low-risk refactors (0.5.6) and fixture-driven fixes (0.5.7–0.5.8).

## [0.5.4] - 2026-07-25

- **`compress_many()`** — batch ``compress()`` over a list of conversations.
- Example: `examples/agent_pipeline.py` for ``type="agent"`` tool/task threads.

## [0.5.3] - 2026-07-24

- **`recommend_preset()`** — pick the mildest preset (low → medium → high) that fits a token budget.
- **`CompressionStats.token_savings_pct`** — percentage tokens saved; included in ``to_dict()``.
- Example: `examples/pick_preset.py`.

## [0.5.2] - 2026-07-22

- **`OpenAIBackend`** — optional `api_key` / env (`OPENAI_API_KEY`); no manual client required.

## [0.5.1] - 2026-07-22

- **`ClaudeBackend`** — shortcut for Anthropic Claude (`ANTHROPIC_API_KEY` or `api_key=`).
- **`GeminiBackend`** — optional `model_name` + `api_key` / env (`GOOGLE_API_KEY`, `GEMINI_API_KEY`).
- Examples: `examples/llm_tier_claude.py`, `examples/llm_tier_gemini.py`.

## [0.5.0] - 2026-07-22

- **`compress_async()`** — async wrapper around ``compress()`` for asyncio apps.
- **`compare_presets()`** — dry-run low/medium/high on the same messages and compare stats.
- **`CompressionStats.to_dict()` / `CompressionResult.to_dict()`** — JSON-friendly export.
- **`GeminiBackend`** — Google Gemini Tier 2 adapter (optional ``google-generativeai``).
- Example: `examples/benchmark_presets.py`.

## [0.4.0] - 2026-07-20

- **`preview()` / `dry_run=True`** — simulate compression and get stats without changing messages (Tier 1 only; no LLM calls).
- **`fits_budget()`** — check whether messages would fit a token budget after compression.
- **`CompressionStats.warnings_emitted`** — pipeline warnings collected during a run.
- **`OpenAICompatibleBackend`** — vLLM, LM Studio, LocalAI, and other OpenAI-compatible servers.
- Example: `examples/dry_run_preview.py`.

## [0.3.0] - 2026-07-14

- **`estimate_tokens(messages)`** — count tokens before compressing (same tiktoken encoding as budget).
- **Stage registry** — `ContextManager.register_stage()` for custom `BaseStrategy` stages in `stages=[...]`.
- **Tier 2 `llm_mode`** — `replace_all` (default), `dedupe_only`, or `summarize_only`.
- Example: `examples/estimate_and_stats.py`.

## [0.2.0] - 2026-05-24

- **`return_stats=True`** on `ContextManager.compress()` returns a `CompressionResult` with token/turn counts, stages run, and per-stage turn deltas.
- **Tier 2 deduplication** implemented in OpenAI, Anthropic, and Ollama adapters (LLM selects indices to keep).
- **GitHub Actions CI** runs `pytest` on Python 3.10–3.13.
- Added **`CONTRIBUTING.md`** with contribution and review expectations.

## [0.1.0] - 2026-04-19

- Initial release by Taha Azizi.
- Tier 1 pipeline (filler, repetition, resolution, recency, budget) and optional Tier 2 `LLMBackend` (OpenAI, Anthropic, Ollama adapters).
