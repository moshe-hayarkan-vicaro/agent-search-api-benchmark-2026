# Agent Search API Benchmark — December 2026

Raw data and scoring code for the Vicaro benchmark of Exa, Parallel, Serper/Google and Tavily.

## Design
- 30 fixed queries across six categories.
- Top 10 results per call.
- Three repetitions for Exa Auto, Parallel default, Serper/Google and Tavily basic: 360 calls.
- Additional controlled Tavily basic/advanced comparison: 180 calls.
- No answer generation, content extraction or LLM judging.
- Ground-truth domains frozen before the first run.

## Headline results (25 single-source tasks × 3 runs)
See `headline-results.csv`.

- Exa Auto: 84% top-10, 68% rank 1, 627ms median latency.
- Serper/Google: 85.3% top-10, 61.3% rank 1, 1.214s median latency.
- Parallel default: 80% top-10, 64% rank 1, 1.044s median latency.
- Tavily basic: 44% top-10, 12% rank 1, 341ms median latency (controlled run).
- Tavily advanced: 48% top-10, 0% rank 1, 341ms median latency (controlled run).

## Files
- `queries.json`: frozen queries and target domains.
- `*-results.json`: every URL returned per call, latency, bytes and status.
- `tavily-modes-results.json`: controlled basic/advanced comparison.
- `per-query-ranks.csv`: target rank or miss per repetition.
- `headline-results.csv`: aggregate metrics.
- `score.py`: scoring script.
- `run_*.py`: provider runners, requiring API keys in environment variables.

## Caveats
Expected-domain retrieval is not answer accuracy. Source targets are opinionated, especially niche discovery. All providers were measured from one cloud environment on 2026-12-14. Pricing is a snapshot. Brave and Jina are not measured: Brave required a card, Jina returned insufficient balance. Perplexity had no confirmed free quota.

Published by Vicaro: https://vicaro.com

## Controlled Tavily mode comparison
The controlled run interleaved basic and advanced on the same 30 queries, three times each (180 calls, all HTTP 200).

| Mode | Rank 1 | Top 5 | Top 10 | Median latency | Cost per 1k official-source top-10 hits |
|---|---:|---:|---:|---:|---:|
| Basic | 9/75 (12%) | 24/75 (32%) | 33/75 (44%) | 341ms | $18.18 |
| Advanced | 0/75 (0%) | 21/75 (28%) | 36/75 (48%) | 341ms | $33.33 |

Advanced found three additional top-10 task-run hits, but rank-one dropped from 9 to 0 and top-five from 24 to 21.

## Cost basis
- Exa Auto: $7/1k requests.
- Parallel default advanced: $5/1k requests.
- Serper Starter: $1/1k queries ($50/50k, six-month expiry).
- Tavily basic: $8/1k; advanced: $16/1k at $0.008/credit PAYG.
Cost per successful retrieval = list price / official-source top-10 rate. Excludes inference, extraction, retries and multi-search loops.

## Source diversity
Mean expected source families in top 10 across five diversity tasks: Exa 1.6, Serper 1.47, Parallel 1.0, Tavily 0.6 (both modes). Unique hosts: Exa 7.41, Serper 8.42, Parallel 6.79, Tavily 8.97 (basic) / 8.90 (advanced). Host count is not source quality.

## Public benchmark comparison
cloro-dev/web-search-api-benchmark covers 2,182 questions and measures answer accuracy with a fixed reader/grader, not source-domain Hit@10. cloro sells a tested API and discloses it; raw data is public. Vendor-run evals from Tavily and Exa rank their own product first, so treat them as engineering artifacts.
