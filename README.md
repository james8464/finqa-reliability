# FinQA Reliability Lab

On a question about preferred stock and equity obligations, GLM wrote `3329 ÷ 1246` and gave **2.67031**. Put it into a calculator and you get **2.67175** to five decimal places. The second number matched the answer in FinQA.

I wanted to see how often I could fix an answer just by running the maths the model had already written down. So I kept the first response to each of 1,147 financial questions and scored it twice. I did this for four models.

[Open the results](https://james8464.github.io/finqa-reliability/) · [Compare two models](https://james8464.github.io/finqa-reliability/compare.html) · [Read the one-page note](FinQA-Research-Note.pdf)

## Where it helped

GLM got 120 answers right that it had originally got wrong. It also lost 18 that were right to begin with. With Qwen the numbers went the other way. I’d have been better off keeping its written answer on 63 questions, and running the calculation on just five.

| Model | Stated | Executed | Fixed | Newly wrong | Change in percentage points |
|:---|---:|---:|---:|---:|---:|
| GLM-5.3 Flash | 755 | 857 | 120 | 18 | **+8.89** |
| Hy4 Flash Free | 867 | 857 | 2 | 12 | −0.87 |
| DeepSeek V4.1 Flash | 858 | 847 | 0 | 11 | −0.96 |
| Qwen3.8 Flash | 869 | 811 | 5 | 63 | **−5.06** |

The part I’d be careful with is the 8.89 in the first row. The scoring rule allows an absolute error of 0.00005. When I changed that to 0.0005, **82 of those 120 answers passed either way**. GLM’s overall gain fell from 8.89 percentage points to 1.83.

You can [inspect those 82 questions](https://james8464.github.io/finqa-reliability/explore.html?model=glm-5.3-flash&from=fixed&to=both#records). That puts the original errors somewhere between the two cutoffs. They can’t tell me whether the model rounded deliberately.

## Two answers apart

Qwen scored 869 and Hy4 scored 867 on their written answers. That gap of two came from **31 questions only Qwen got right and 29 only Hy4 got right**.

[Open that comparison](https://james8464.github.io/finqa-reliability/compare.html) and switch from **Written answers** to **Calculations**. Now Hy4 gets 75 on its own and Qwen gets 29. You can filter the table by company and download the rows behind each count.

## Checking the numbers

The [data](outcomes.csv) contains 4,588 scored responses, with anonymous IDs so you can match the same question across models. Invalid answers count as wrong. The original prompts, replies and inference code aren’t in this release, so you can reproduce the tables but you can’t independently re-mark a reply.

I used the Python standard library throughout. To check the results, run these commands from the repository folder with Python 3.9 or newer.

```sh
python3 analyse.py
python3 overlap.py
python3 -m unittest -v
```

The first two commands print the [original scores](summary.csv) and [all 24 model comparisons](overlap.csv). You don’t need an API key. The [study notes](METHODS.md) cover company weighting, confidence intervals, the smaller follow-up samples and how to rebuild the explorer.

James Durup · Independent student project · November 2026

[Chen et al., FinQA (EMNLP 2021)](https://aclanthology.org/2021.emnlp-main.300/) · Example AAL/2013/page_172.pdf-2 · [Dataset licence](FINQA-LICENSE.txt) · [Project licence](LICENSE)
