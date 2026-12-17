# RQA-50

RQA-50 compares five web search APIs: Exa, Valyu, Parallel, Linkup and Keenable. Each API gets a research question as written, and the study asks how much of an expert answer to that question is stated in the results the API returns.

The questions and their grading rubrics come from [ResearchQA](https://huggingface.co/datasets/realliyifei/ResearchQA) (test split, revision `bf8a4cf`). A ResearchQA rubric lists what a good literature-review answer to the question should say. The study draws 50 questions across 7 research domains. Claude tagged each question's rubric items as checkable or not, giving 7.2 checkable items per question on average. Each item is then checked against the documents each API returned.

The study measures retrieval only. No answer is written, and no model rewrites the query. The design was frozen on 2026-12-11, before the main run, and every decision behind it is listed in [`config/protocol.json`](config/protocol.json). Changes made after the freeze are listed in [`AMENDMENTS.md`](AMENDMENTS.md).

## Results

Main run: 50 questions × 5 APIs, called on 2026-12-11 between 15:17 and 15:47 UTC. Values are means over questions, with 95% bootstrap intervals (10,000 resamples of questions). No call failed.

| API | FOUND | 95% CI | HANDED_OVER | 95% CI | SURVEYS_KEPT | 95% CI |
|---|---:|---|---:|---|---:|---|
| Parallel | 0.695 | 0.610–0.777 | 0.576 | 0.494–0.658 | 0.878 | 0.832–0.919 |
| Exa | 0.685 | 0.604–0.760 | 0.619 | 0.531–0.704 | 0.853 | 0.800–0.901 |
| Keenable | 0.665 | 0.571–0.756 | 0.656 | 0.565–0.743 | 0.863 | 0.813–0.908 |
| Linkup | 0.566 | 0.459–0.665 | 0.511 | 0.416–0.601 | 0.862 | 0.816–0.900 |
| Valyu | 0.212 | 0.134–0.296 | 0.327 | 0.244–0.413 | 0.298 | 0.205–0.394 |

Paired comparisons on FOUND (paired bootstrap; full table in [`results/pairwise.csv`](results/pairwise.csv)):

- Parallel, Exa and Keenable are statistically tied with each other.
- Parallel and Exa score higher than Linkup. Keenable vs Linkup is a tie: the difference is +0.100, with an interval of −0.007 to +0.207.
- All four score higher than Valyu.

| API | results returned | kept | removed as surveys | distinct papers | chars / result | median latency | cost / call |
|---|---:|---:|---:|---:|---:|---:|---:|
| Exa | 9.9 | 6.0 | 3.8 | 7.9 | 2,581 | 0.72 s | $0.007 |
| Valyu | 4.5 | 2.6 | 1.0 | 3.6 | 5,685 | 4.80 s | $0.0015 |
| Parallel | 10.0 | 5.5 | 4.1 | 4.1 | 1,479 | 1.93 s | $0.005 |
| Linkup | 10.0 | 3.9 | 5.8 | 2.2 | 2,173 | 1.47 s | $0.005 |
| Keenable | 10.0 | 5.5 | 3.6 | 4.1 | 3,028 | 0.83 s | $0.004 |

All columns are means per question. "Distinct papers" counts the different scholarly papers among the results, identified from the URL or the page's citation tags. Costs come from the vendors' responses ("reported") or their price pages ("documented"); see [`results/results.json`](results/results.json). The tables generated from the run are in [`results/RESULTS.md`](results/RESULTS.md), and FOUND by domain is in [`results/per_domain.csv`](results/per_domain.csv).

## How to read the results

**FOUND** is the headline. It is the share of a question's checkable rubric items that are stated in at least one kept result. A result counts only if the study could fetch the page at the URL the API returned.

**HANDED_OVER** is the same measure applied only to the text the API itself returned with each kept result (snippets, excerpts or highlights). This text is what an agent sees without fetching any pages. For example, Valyu's HANDED_OVER is higher than its FOUND: its own text reaches items that the fetched pages did not.

**SURVEYS_KEPT** is FOUND computed before survey and review articles are removed. The headline drops surveys because a review restates the literature the question asks about, and the goal is to count research someone could cite. On every API except Valyu, adding surveys back lifts the score to about 0.85–0.88. Most of the rubric content these APIs reach sits in review articles.

Before scoring, each result list goes through these steps:

1. Results are identified, and duplicates are removed (the same paper, or the same normalized URL).
2. Copies of the ResearchQA paper and dataset are removed, using a blocklist plus the paper's arXiv id, DOIs, OpenAlex work and title.
3. Documents that contain the question verbatim are removed.
4. Surveys are removed.

Removals are listed one by one in [`results/removals.csv`](results/removals.csv). No result was removed as a leak or as a verbatim copy of a question in the main run.

Keep in mind when comparing scores:

- **50 questions.** Intervals are wide (about ±0.08). Gaps between the top three are within noise.
- **Each API was called once, on one day,** against its live release. None of the APIs has a version parameter.
- **Default settings,** with one exception: Exa was asked for `contents.highlights`. Its default returns no page text, which would make its HANDED_OVER zero. Valyu's defaults return at most 5 results with a relevance threshold of 0.5, and the study restricted Valyu to its academic sources. This partly explains its low score. Each request shape is in [`config/apis.json`](config/apis.json), and the reason for each choice is in `config/protocol.json` (D09–D16).
- **One document can carry a question.** [`results/flags.csv`](results/flags.csv) lists 341 cases where a single kept document supports more than 60% of a question's items.
- **Fetching.** Pages were fetched with Serper's scrape endpoint, a commercial scraper that gets past bot checks and does not apply robots.txt. Only the returned URL was fetched; links and PDFs inside the page were not followed. Fetch failures ranged from 0.6% (Valyu) to 7.9% (Keenable) of results.
- **The judge.** Support was judged by `claude-opus-5-5`. For each item the judge marks as supported, it must give an exact quote from the document, and a "yes" counts only if that quote is found in the text. In the main run, 98% of Claude's claimed quotes matched.

  A second judge, `gpt-6.1-terra`, re-judged a seeded random 10% of judgment units. The two judges agreed on 87% of points (Cohen's κ 0.71). Claude said "supported" more often than GPT: 770 times against 578 on the same points. Absolute scores therefore lean lenient. The ranking would only change if the leniency differed between APIs. Both tables are in `results/RESULTS.md`.
- **Rubric coverage is not answer quality.** A high FOUND means the material for an expert answer is in the results. It does not mean the results are the best sources.

## Disclosure

- **Vendor accounts.** Exa, Valyu, Parallel and Linkup gave the study owner credits. Keenable was used on its free monthly quota. Serper (the page fetcher, not one of the APIs compared) was used on its free quota.
- **Judges.** `claude-opus-5-5` (Anthropic) ran through the owner's Claude subscription. `gpt-6.1-terra` (OpenAI) ran through the owner's ChatGPT login. Both judges ran in isolation, with no tools, web search, MCP servers, memory or user configuration. Any judgment whose log showed a tool call was void (protocol D03).
- **Commercial ties.** A check on 2026-12-11 found no direct supply, partnership or investment tie between Anthropic or OpenAI and any of the five vendors. Some investors are shared. Menlo Ventures, an Anthropic investor, reportedly led Exa's December 2026 round. Spark Capital, an Anthropic investor, and Khosla Ventures, an OpenAI investor, back Parallel. The owner ruled that these shared investors are not a commercial tie (D04). None of the five vendors' docs names an Anthropic or OpenAI model in its search pipeline. Linkup (for its standard and deep depths; this study used fast) and Valyu (in its source router) mention unnamed third-party LLMs.
- **Blindness.** Per-vendor pilot scores were withheld from the owner until the design was frozen (D28).

The source facts are in [`config/disclosure.json`](config/disclosure.json).

## Reproducing

Requirements:

- Python 3.12 and [uv](https://docs.astral.sh/uv/).
- API keys in `.env` (see `.env.example`).
- For judging: the `claude` CLI and the `codex` CLI, logged in.

```sh
uv sync
uv run pytest                                              # 109 tests
uv run scripts/run_search.py --set main --tag main        # skips calls already saved in data/runs/main/
uv run scripts/process_run.py --tag main                  # OpenAlex ids, leak/verbatim/survey filters, page fetch
uv run scripts/judge_run.py --tag main --judge claude
uv run scripts/judge_run.py --tag main --judge codex --sample 0.1
uv run scripts/score_run.py --tag main --out results
uv run scripts/judge_agreement.py --tag main --out results   # run after score_run.py
```

The 250 raw API responses of the main run are committed in `data/runs/main/`, so processing can be rerun without calling the APIs again. The fetched page texts and the judge caches are not committed. A rerun therefore fetches pages again, gets new judge outputs, and may differ slightly. The question draw is seeded (`config/seed.json`), and `scripts/draw_questions.py` writes `config/questions.json` and `config/rubric_tags.json`.

## Files

- `config/`: seed, dataset pin, question draw and rubric tags, API request templates, blocklist, protocol decisions D01–D30, judge settings, disclosure facts
- `prompts/`: tagging, survey and support judge prompts
- `rqa50/`: clients, processing, fetcher, judges, scoring
- `scripts/`: draw_questions, run_search, process_run, judge_run, score_run, judge_agreement (plus pilot and checkpoint reports)
- `tests/`: unit tests
- `results/`: outputs of the main run: `results.json`, `table.csv`, `pairwise.csv`, `per_domain.csv`, `per_question.csv`, `removals.csv`, `flags.csv`, `judgments.jsonl`, `judge_agreement.csv`, `judge_quote_match.csv`, `RESULTS.md`
- `data/runs/main/`: raw search responses of the main run (one file per question and API) and `run_meta.json`
- `AMENDMENTS.md`: changes after the freeze
