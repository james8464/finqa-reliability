# Should an analyst run the calculation?

A language model can give a formula and a number that disagree. On one question about a company's equity obligations, the model wrote `3329 / 1246` and reported **2.67031**. The formula gives **2.67175**. In this case, executing it fixes the answer. How often does that work?

[Explore the results](https://james8464.github.io/finqa-reliability/) · [One-page research note](FinQA-Research-Note.pdf) · [Python analysis](analyse.py) · [Paired outcomes](outcomes.csv)

## One strategy, four different outcomes

I compared each model's stated answer with the result of running the calculation in the **same response**. Each model saw the same 1,147 FinQA questions. The counts below show how often each output matched the reference within an absolute tolerance of 0.00005.

| Model | Stated | Executed | Fixed | Newly wrong | Change in percentage points |
|:---|---:|---:|---:|---:|---:|
| GLM-5.3 Flash | 755 | 857 | 120 | 18 | **+8.89** |
| Hy4 Flash Free | 867 | 857 | 2 | 12 | −0.87 |
| DeepSeek V4.1 Flash | 858 | 847 | 0 | 11 | −0.96 |
| Qwen3.8 Flash | 869 | 811 | 5 | 63 | **−5.06** |

**Why the scoring rule matters.** When I relaxed the tolerance to 0.0005, GLM picked up 83 more matches on its stated answers and just two on its executed results. The gain fell to **1.83 points**, with a 95% interval from −0.73 to +3.77. For an investment analyst, the next question is how often the discrepancy would change a decision.

## Does the pattern transfer?

I re-scored two archived samples separately from the main test set. Each model contributed one pair per question. The answer and calculation share a response hash. [Download the 60 pairs](additional.csv) or run `python3 compare_samples.py` to see both thresholds.

| Sample | Questions per model | GLM stated → executed | Other three models, each |
| --- | ---: | ---: | ---: |
| FinQA development subset | 12 | 8 → 12 | 10 → 10 |
| Constructed arithmetic checks | 3 | 3 → 3 | 3 → 3 |

At the looser threshold, GLM’s development result changes to 10 → 12. Qwen’s test-set decline did not recur in this subset. The constructed cases cover revenue growth (40 to 46), total debt (125 plus 750) and a cash ratio (63 over 84). Every model already answered all three correctly, leaving no room to improve. These small exploratory samples cannot establish transfer to a different real-world benchmark.

## Reproduce the results

Use Python 3.9 or newer. The analysis runs offline with the standard library.

```sh
python3 analyse.py
python3 -m unittest -v
```

The first command prints all eight rows in [summary.csv](summary.csv). The second checks the paired inputs and reproduces the counts and company-level bootstrap intervals. Open [index.html](index.html) locally to compare both tolerances.

## What the data supports

- **Sample.** Each of the 4,588 rows contains one first-pass model and question pair. The anonymous question and company IDs align across models. The four flags record whether each output matched at the primary and relaxed thresholds. Invalid outputs count as failures.
- **Uncertainty.** For each of 10,000 draws, the analysis resamples 100 companies with replacement and keeps their questions together. The original study planned eight comparisons across two designs. This extract covers four within-response comparisons. The primary 99.375% intervals retain the original adjustment. The relaxed 95% intervals are exploratory.
- **Scope.** This release reproduces aggregate results from scored outcomes. It omits original filings, inference code and model responses. Readers cannot regenerate predictions or independently adjudicate the answers from this extract. The study measures agreement with reference answers, not investment returns.

## Credits

James Durup · Independent student project, November 2026. Codex assisted with study design, implementation, analysis, verification and writing.

[Chen et al., FinQA (EMNLP 2021)](https://aclanthology.org/2021.emnlp-main.300/) · Example AAL/2013/page_172.pdf-2 · [Dataset licence](FINQA-LICENSE.txt) · [Project licence](LICENSE)
