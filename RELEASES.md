# Release notes

Versions are **[SemVer](https://semver.org/)**. The canonical changelog is [`CHANGELOG.md`](CHANGELOG.md). This file is the GitHub-style narrative for maintainers cutting tags.

**Current package version:** `0.8.3`

Sources that must match before a PyPI upload (CI runs `python scripts/check_version.py`):

| Source | Field |
|--------|--------|
| `pyproject.toml` | `[project] version` |
| `contextpress/__init__.py` | `__version__` |
| `CHANGELOG.md` | latest `## [x.y.z]` heading |
| `CITATION.cff` | `version` |
| git tag | `v{version}` on the release commit |
| PyPI | `pip index versions contextpress` |

Do not retag `main`/`dev` from a machine that has not verified the table above.

---

## 0.8.3 — 2027-01-01

### Why this release

0.8.2 found that filler removed `so` from the asked sentence on two 20k works. The content words stayed, and the sentence did not.

### Changes

- `rag_doc` filler keeps `so`. Chat and agent still strip it.
- Asked sentence kept **80% → 100%** at 20k. Anchor words stay **100%**.
- Pasted 8k `low` save **6.1% → 5.9%**. Chunked 8k `high` save stays **57.7%**.

Tag: `v0.8.3`

---

## 0.8.2 — 2026-12-27

### Why this release

Anchor-word retention was **100%** on the long-prose headline, and that did not show whether the asked sentence was still intact. The new check found one real rewrite: filler turned `well-known` into `-known`.

### Changes

- Long-prose study reports **sentence kept** beside anchor words.
- Filler leaves hyphenated compounds alone.
- Asked sentence kept: **100%** at 2k and 8k, **80%** at 20k. The 20k misses are filler removing `so`. Anchor words stay **100%**.

Tag: `v0.8.2`

---

## 0.8.1 — 2026-12-26

### Why this release

The name regex treated any two capitalized words as a name. At the start of a sentence that catches pairs such as `The Thing` and `As Mars`, and those pairs were pinned back onto `rag_doc` `medium` and `high`.

### Changes

- Sentence-start pairs whose first word is an opener are not names, unless the same pair also appears mid-sentence.
- A real name at the start of a sentence, such as `Ada Lovelace`, is still pinned.
- Name and number caps are unchanged.
- Chunked 8k `high` save **57.5% → 57.7%**. Names and the asked sentence stay **100%**.

Tag: `v0.8.1`

---

## 0.8.0 — 2026-12-25

### Why this release

On the 222-item study, chat `medium` saves **23.5%** and loses **22.6%** of critical facts. Chat `low` saves **5.9%** and loses **1.6%**. The docs already said to start chat on `low`. The library default now matches that.

### Changes

- `ContextManager(type="chat")` defaults to `low`.
- `rag_doc` and `agent` keep their current defaults.
- `compression="medium"` and `compression="high"` still work. Chat `medium` and `high` behavior is unchanged.
- README, the preset guide, and `recommend_preset` say the chat default is `low`.

The 222-item study was not rerun. Chat `medium` and `high` did not change.

Tag: `v0.8.0`

---

## 0.7.15 — 2026-12-24

### Why this release

0.7.14 could cut text you wrote if it contained `Kept names:` or `Kept figures:`. This release closes the 0.7 series.

### Changes

- Budget protects and shortens only the pin lines the pipeline appended.
- System truncation counts the role prefix.
- The 222-item report is republished from the current code. Chat rows are unchanged.

Tag: `v0.7.15`

---

## 0.7.14 — 2026-12-23

### Why this release

On `rag_doc` `medium` and `high`, pins were appended after budget, and preview skipped them. A call could return more tokens than `token_budget`, and `fits_budget` could say the prompt fit. On one probe, preview reported 237 tokens for a 474 budget and compress returned 504.

### Changes

- Pins run after every stage except budget, including preview / dry-run.
- If `token_budget` is set, budget runs on the pinned thread.
- The pin turn is protected the same way as the last two non-system turns.
- If the thread is still over budget, pin lines are shortened from the end and a warning is emitted.
- Chat, agent, `low`, and calls with no `token_budget` are unchanged.
- Long-prose scoring treats `_Chronicle_` as Chronicle. The 20k asked-sentence rows are **100%**.

Tag: `v0.7.14`

---

## 0.7.13 — 2026-12-21

### Why this release

A blank line can split the asked sentence across two sections. Trim kept the section the question quotes and dropped the next one, so the end of that sentence left the prompt. Keeping the whole next section costs tokens. The asked sentence is the quality check, so that cost is accepted.

### Changes

- `rag_doc` `high`: if the best matching section does not end a sentence, keep the next section.
- Chat and agent are unchanged.
- Chunked 8k `high` asked sentence **98.7% → 100%**. Save **61.3% → 57.5%**. Info loss **0.3% → 0%**.

Tag: `v0.7.13`

---

## 0.7.12 — 2026-12-15

### Why this release

On a chunked article, repetition dropped the earlier of two similar sections. The question quotes that earlier section, so the asked sentence left the prompt and a later copy stayed. French Revolution at 8k kept **57%** of the asked sentence on `low`, `medium`, and `high`.

### Changes

- `rag_doc` repetition keeps the last user turn and any turn whose best sentence scores at least 0.3 against it. The other duplicate is dropped.
- Chat and agent are unchanged.
- Chunked 8k `high` anchor **95.2% → 98.7%** at **61.3%** save. Chunked 8k `low` anchor **96.4% → 100%**. Names on that `low` cell **98.5% → 96.6%**.

Tag: `v0.7.12` (local until published)

---

## 0.7.11 — 2026-12-15

### Why this release

0.7.10 raised the name cap to 240 and shipped without a new long-prose run. The published table was still the cap-160 result. The gate was: pasted 20k `high` names at least 98%, save at least 95%, and chunked `high` names, numbers, and the asked sentence holding.

### Changes

- No compressor change.
- The 12-work study, re-run on 0.7.10: pasted 20k `high` names **100%** (was **90.2%**), save **97.1%** (was **97.2%**), info loss **0.4%** (was **7.0%**). Chunked 8k and 20k `high` names stay **100%**.
- The study text no longer says figures outside the asked section are dropped.

Tag: `v0.7.11`

---

## 0.7.10 — 2026-12-14

### Why this release

The 160 name cap still dropped the tail of one 20k page (235 names). A relevance sort of those same 160 slots would not raise the pooled name score, because the score counts every name in the passage. Raising the cap is what moves that score. The sort is only the rule for a document that still exceeds 240.

### Changes

- `rag_doc` `medium` / `high`: `Kept names:` cap is **240**.
- Over the cap, keep names whose sentence scores highest against the last user turn. Ties stay first-seen.
- At or under the cap, order stays first-seen.
- Number cap stays **120**. URLs, paths, and ids stay at **40**.

Tag: `v0.7.10` (local until published)

---

## 0.7.9 — 2026-12-13

### Why this release

The pin-cap series ended at 0.7.8. The remaining gap was which preset to start with. Chat `medium` saves about as many critical facts as it spends. A pasted chapter is the opposite: `medium` keeps the asked sentence, the numbers, and the names, and still cuts about half the tokens.

### Changes

- README: start chats on `low`, a pasted chapter on `medium`, and `high` only when the prompt has to be small.
- The default stays `medium`. The compressor is unchanged from 0.7.8.

Tag: `v0.7.9`

---

## 0.7.8 — 2026-10-10

### Why this release

Sorting pins toward the question was the leftover idea after 0.7.7. It is the wrong next cut. Numbers on `high` are already **100%** at 8k and 20k. Name loss is a full cap of 40 on the name-dense works, and the benchmark counts every name in the passage, so a different set of 40 names does not raise the score.

### Changes

- `rag_doc` `medium` / `high`: `Kept names:` cap is **160**, still first-seen.
- Number cap stays **120**. URLs, paths, and ids stay at **40**.
- Chat and agent still do not pin.

On the 12-work long-prose corpus, monolith 20k `high` names went from **45.8% to 90.2%** at **97.2%** mean save. Chunked 20k `high` names went from **73.2% to 100%** at **78.9%** save, and information loss fell from **18.6% to 0.3%**. Chunked 8k `high` names and numbers are **100%** at **61.2%** save (anchor **95.2%**).

Tag: `v0.7.8` (local until published)

---

## 0.7.7 — 2026-10-04

### Why this release

0.7.6 pins names on their own line, but every other critical span still shares one cap of 40. A pasted chapter drops more than 40 numbers, so the rest never appear. Numbers are short. URLs are not.

### Changes

- `rag_doc` `medium` / `high`: numbers, decimals, and ISO dates pin up to **120**. URLs, emails, paths, and identifiers stay at **40**.
- One `Kept figures:` line. Numbers come first.
- `Kept names:` stays capped at **40**.
- Chat and agent still do not pin.

On the 12-work long-prose corpus, monolith 20k `high` passage numbers went from **84.0% to 100%** and mean save stayed **98.0%**. Chunked 8k `high` numbers are **100%** at **61.4%** save (names **89.6%**, anchor **95.2%**). Chunked 20k `high` numbers are **100%** at **79.3%** save (names **73.2%**).

Tag: `v0.7.7`

---

## 0.7.6 — 2026-09-30

### Why this release

0.7.5 pins numbers, URLs, paths, dates, and ids. It does not pin the two-word names the long-prose study counts. On chunked `high` those names were kept at **44.7%** (8k) and **33.3%** (20k). Putting them on the figure line would take slots away from numbers.

### Changes

- `rag_doc` `medium` / `high`: dropped two-word names are appended once, on the same turn as `Kept figures:`.
- The line is `Kept names: Ada Lovelace; John Smith`. Cap **40**, separate from the figure cap.
- A name already present in the output is not repeated. A newline does not form a name.
- Chat and agent still do not pin.

On the 12-work long-prose corpus, chunked 8k `high` name retention went from **44.7% to 89.6%** at **61.5%** mean save (numbers **95.6%**, anchor **95.2%**). Chunked 20k `high` names went from **33.3% to 73.2%** at **79.3%** save. Monolith 20k `high` names went from **2.1% to 45.8%**. Passage-number retention is the same as 0.7.5.

Tag: `v0.7.6` (local until published)

---

## 0.7.5 — 2026-09-29

### Why this release

Chunked `high` finally kept the asked section (0.7.4) but still dropped most passage numbers sitting in trimmed or sentence-cut prose. Reviewers read that as “high deletes the document.” Re-stuffing the dropped text would erase the savings; pinning the numeric spans does not.

### Changes

- `rag_doc` `medium` / `high` only: after trim, recency, or long-turn cuts, missing critical spans are listed once on the trim stub or a compressed turn (`Kept figures: …`, cap **40**).
- ``CompressionStats.pinned_fact_count`` for observability. Chat/agent stay at 0.
- Shared span extraction lives in ``contextpress.critical_spans`` (benchmarks import the same helpers).

### Measured (12-work long-prose corpus)

- Chunked 8k `high`: mean save **62.4%**, anchor **95.2%**, passage numbers **95.6%** (numbers were **49.2%** on 0.7.4).
- Chunked 20k `high`: mean save **80.0%**, anchor **96.3%**, passage numbers **94.1%** (was **42.0%**).
- Question turn byte-identical **204/204**.

Tag: `v0.7.5`

---

## 0.7.4 — 2026-09-27

### Why this release

On chunked documents, `high` deleted the middle of the passage, which is often the section the question asked about. Filler also rewrote filler words inside that question.

### Changes

- `rag_doc` filler leaves the last user turn unchanged.
- `rag_doc` trim keeps a middle turn when its best sentence has TF-IDF cosine ≥ 0.3 against that question, then still drops the other middle turns.
- Chat and agent behavior is unchanged.

On the 12-work long-prose corpus, the question is byte-identical in **204/204** runs. Chunked 8k `high` anchor retention went from **69.5% to 95.5%** while mean save stayed at **62.8%** (floor was 40%). Chunked 20k `high` anchor retention went from **43.9% to 96.7%** with mean save **80.2%** (floor was 50%).

Tag: `v0.7.4` (local until published)

---

## 0.7.3 — 2026-09-27

### Why this release

A chapter pasted as one user message never reached recency or trim, so `medium` and `high` saved the same ~6% as `low`. The long-prose study set the gate: move that pasted-chapter row without moving chunked sections.

### Changes

- `rag_doc` `medium` / `high`: turns over 1,500 cl100k tokens, except the last user turn, keep query-matching sentences (cosine ≥ 0.3) plus a lead. `medium` fills to about one third of the sentences (four-sentence lead). `high` keeps a two-sentence lead and the matches.
- `low`, chat, and agent presets are unchanged. Shorter turns still use turn-level recency.

On the 12-work long-prose corpus, monolith 8k `medium` mean save went from **6.1% to 57.2%** with **100%** anchor-word retention. Monolith 20k `high` is **99.1%** save and **94.3%** anchor retention. Chunked 8k `medium` median stayed **10.4%**. `high` drops figures that sit outside the kept sentences (20k monolith number retention **0.4%**). Pinning those spans is 0.7.5.

Tag: `v0.7.3` (local until published)

---

## 0.7.2 — 2026-09-23

### Why this release

While 0.7.0 and 0.7.1 optimized lexical and alias stages, recency summarization was repeatedly instantiating `Tokenizer("english")` and loading NLTK punkt tables on every summarized turn (~40 ms each). Caching these components drops per-turn summarization to ~0.8 ms.

### Changes

- Cache Sumy tokenizer and LSA summarizer components on first import in `recency`.
- Precompile alias replacement regex patterns across turns and optimize word extraction.
- Precompile filler cleanup regex patterns.
- Add `CompressionStats.tokens_per_second` for compression throughput tracking.
- Add regression test for input messages immutability (AUDIT T1).

Tag: `v0.7.2` (local until published)

---

## 0.7.1 — 2026-09-22

### Why this release

The 0.7.0 lexical fix exposed the next costs on repeated production calls:
alias candidate validation repeated the same string work, bundled rewrite plans
were rebuilt for every compression, and stage statistics re-tokenized unchanged
cloned turns after every stage.

### Changes

- Fuse alias candidate validation without changing which phrases qualify.
- Cache immutable bundled lexical plans by dictionary + tokenizer encoding.
- Reuse exact per-turn token counts within one pipeline run.

On the cached 222-item corpus, 888 compressions fell from **216s to 39s** on the
same machine. Median `low` latency fell from ~280ms to ~34ms; `medium` from
~312ms to ~68ms; `high` from ~299ms to ~56ms. Token savings are unchanged apart
from small pre-existing extractive-summary variation.

Tag: `v0.7.1` (local until published)

---

## 0.7.0 — 2026-09-17

### Why this release

Profiling (not the earlier “recount tokens / reuse TF-IDF” guess) showed the **lexical** stage compiling ~20k unigrams into one regex (~200 ms per few-KB turn). `return_stats` vs not was a wash. Sumy LSA is real (~15–30 ms per summarized turn) but is not the `low` preset.

### Changes

- Lexical unigrams: word-boundary **hash lookup**. Multi-word dicts unchanged.
- `CompressionStats.elapsed_ms` and `elapsed_ms_by_stage`.
- NLTK bootstrap only when resolution runs; Sumy imported only when recency summarizes.
- TF-IDF cosine via `linear_kernel` (L2-normalized, same scores).

No new stages. Token-save / fact-retention tables from 0.6.14 still apply.

Tag: `v0.7.0` (local until published)

---

## 0.6.14 — 2026-09-16

**Docs / measurement.** README and [`benchmarks/INFO_FIDELITY.md`](benchmarks/INFO_FIDELITY.md) publish the post-0.6.13 numbers: `medium` is recency (not trim). Overall: **low 6.0% save / 1.6% fact loss**; **medium 22.7% / 15.2%**; **high 47.7% / 27.3%**, plus chat / rag_doc / agent splits.

Tag: `v0.6.14` · PyPI: `contextpress==0.6.14`

---

## 0.6.13 — 2026-09-14

### Why this release

`trim` on **medium** was collapsing the middle of long chats, so “medium” looked like “high” on token save **and** fact loss (~48% tokens / ~27% facts). That was the wrong default for people who wanted recency without deleting mid-thread turns.

### Changes

- **`medium` no longer runs `trim`.** Preset is wording stages + **recency**. Opening turns and the last three non-system turns stay; older leftover turns may still be shortened.
- **`trim` stays on `high`**, or via `stages=["trim", ...]`.
- **Prompt caching:** re-compressing a full history can bust exact-prefix caches and raise cost. Added `compare_cache_tradeoff()` to compare cached-raw vs compressed-uncached effective input tokens.
- README documents cache-safe patterns (compress the tail, compact once then append).

### Upgrade notes

- If you depended on medium dropping the middle of the thread, pass `compression="high"` or include `"trim"` in `stages=`.
- `low` is unchanged (wording only).
- After this release, do not quote the old “medium ≈ 47% tokens” figure; use the 0.6.14 fidelity tables.

Tag: `v0.6.13` · PyPI: `contextpress==0.6.13`
