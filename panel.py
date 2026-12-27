"""Read the matched first-pass outcomes shared by the FinQA analyses."""

import csv
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODELS = {
    "glm-5.3-flash": "GLM-5.3 Flash",
    "hy4-flash-free": "Hy4 Flash Free",
    "deepseek-v4.1-flash": "DeepSeek V4.1 Flash",
    "qwen3.8-flash": "Qwen3.8 Flash",
}
FLAGS = ("stated", "executed", "stated_relaxed", "executed_relaxed")
COLUMNS = ("model", "question", "company", *FLAGS)
RULES = ("primary", "relaxed")
LABELS = ("neither", "fixed", "lost", "both")


@dataclass(frozen=True)
class Pair:
    question: int
    company: int
    flags: tuple[int, int, int, int]

    def scores(self, rule):
        start = RULES.index(rule) * 2
        return self.flags[start], self.flags[start + 1]

    def outcome(self, rule):
        stated, executed = self.scores(rule)
        return LABELS[2 * stated + executed]


def load_panel(path=ROOT / "outcomes.csv"):
    """Validate the entire release before returning any results, even under -O."""
    panel = {model: {} for model in MODELS}
    companies = {}
    expected = set(range(1, 1148))
    with path.open(newline="", encoding="utf-8") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != list(COLUMNS):
            raise ValueError(f"Expected columns {COLUMNS}")
        for row in reader:
            where = f"{path.name}, line {reader.line_num}"
            model = row["model"]
            if model not in panel:
                raise ValueError(f"{where}: unknown model {model!r}")
            if None in row or any(row[key] not in ("0", "1") for key in FLAGS):
                raise ValueError(f"{where}: expected four binary flags")
            try:
                q, c = int(row["question"]), int(row["company"])
            except (TypeError, ValueError) as error:
                raise ValueError(f"{where}: invalid question or company") from error
            if q not in expected or not 1 <= c <= 100:
                raise ValueError(f"{where}: out-of-range question or company")
            if q in panel[model]:
                raise ValueError(f"{where}: duplicate question {q} for {model}")
            if companies.setdefault(q, c) != c:
                raise ValueError(f"{where}: inconsistent company for question {q}")
            flags = tuple(int(row[key]) for key in FLAGS)
            if flags[0] > flags[2] or flags[1] > flags[3]:
                raise ValueError(f"{where}: relaxing tolerance removed a pass")
            panel[model][q] = Pair(q, c, flags)

    for model, by_question in panel.items():
        if by_question.keys() != expected:
            raise ValueError(f"{model}: expected all 1,147 questions")
    if len(set(companies.values())) != 100:
        raise ValueError("Expected all 100 companies")
    return {model: [rows[q] for q in sorted(rows)] for model, rows in panel.items()}
