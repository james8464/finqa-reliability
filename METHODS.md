# FinQA study notes

[Back to the results](README.md)

## Which answers changed?

I wanted to know where the 120 GLM fixes went. When I allowed a bit more rounding, [82 of them](https://james8464.github.io/finqa-reliability/explore.html) passed either way. The other 38 still needed the calculation. [Question 514](https://james8464.github.io/finqa-reliability/explore.html?model=glm-5.3-flash&from=neither&to=fixed#records) was the only new fix. That gives 39 in total under the looser rule.

The companies in the sample contributed between 1 and 65 questions each. I tried giving them equal weight, then left each company out in turn and reran the original comparison.

| Model | Per question | Equal weight per company | Range after leaving one company out |
| --- | ---: | ---: | ---: |
| GLM | +8.89 | +8.59 | +8.57 to +9.89 |
| Hy4 | −0.87 | −0.31 | −0.98 to 0.00 |
| DeepSeek | −0.96 | −0.68 | −1.01 to −0.74 |
| Qwen | −5.06 | −6.28 | −5.24 to −4.16 |

All figures are changes in percentage points at the primary tolerance. The range shows how much the sample matters. The [original intervals](summary.csv) address uncertainty separately.

Hy4 stood out. [Ten of its twelve new errors](https://james8464.github.io/finqa-reliability/explore.html?model=hy4-flash-free&company=48&from=lost#records) came from company 48. Leave out those 65 questions and the stated and calculated scores tie. The extract doesn't include the underlying responses, so I can't say why those errors clustered there.

## Checks on two smaller samples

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

For the follow-up, open [explore.html](explore.html) locally. Select a count to inspect the paired scores. The CSV download includes every matching question. You can share the link to the same selection on the hosted page.

```sh
python3 sensitivity.py
python3 sensitivity.py --companies > companies.csv
python3 sensitivity.py --transitions > transitions.csv
python3 sensitivity.py --web > panel-data.js
```

The first command reproduces [the company comparison at both tolerances](sensitivity.csv). The next two give the 100 individual company results per model and rule, then all 16 possible transitions per model. The last command rebuilds the explorer from [outcomes.csv](outcomes.csv). The tests check both published files against that input.

## What the data supports

- **Sample.** Each of the 4,588 rows contains one first-pass model and question pair. The anonymous question and company IDs align across models. The four flags record whether each output matched at the primary and relaxed thresholds. Invalid outputs count as failures.
- **Uncertainty.** For each of 10,000 draws, the analysis resamples 100 companies with replacement and keeps their questions together. The original study planned eight comparisons across two designs. This extract covers four within-response comparisons. The primary 99.375% intervals retain the original adjustment. The relaxed 95% intervals are exploratory.
- **Scope.** This release reproduces aggregate results from scored outcomes. It omits original filings, inference code and model responses. Readers cannot regenerate predictions or independently adjudicate the answers from this extract. The study measures agreement with reference answers, not investment returns.

## Comparing models

[overlap.py](overlap.py) pairs the same question and company IDs across models. Six pairs of models, two outputs and two tolerances give [24 comparisons](overlap.csv). For each pair, `different` counts questions where only one model passed. `net_a` subtracts the second model’s passes from the first’s. The final three columns count companies by which model passed more of their questions, including ties. These comparisons are descriptive. The intervals in `summary.csv` apply to the original within-model comparisons only.
