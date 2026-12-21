"""Visual question answering: question specs and deterministic scoring.

Every question is defined *before* any model output is seen: a closed answer
set, the reference answer source, and the evaluation setting it belongs to.
Scoring is rule-based (no LLM judge). Each response gets exactly one outcome:

* ``correct`` / ``incorrect``: a valid answer that matches / does not match;
* ``abstain``: the model explicitly declines (e.g. "cannot determine");
* ``invalid``: no parseable answer from the allowed set;
* ``unsupported``: the response asserts a finding the reference data cannot
  verify (tracked separately; e.g. "extraprostatic extension" when EPE is not
  annotated). Unsupported claims are counted even when the main answer is correct.
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass, field

OUTCOMES = ("correct", "incorrect", "abstain", "invalid")

ABSTAIN_PATTERNS = (
    r"cannot (be )?determine",
    r"can't (be )?determine",
    r"unable to",
    r"not possible to",
    r"insufficient",
    r"\bunclear\b",
    r"i don'?t know",
    r"not enough information",
    r"not (be )?sure",
    r"\buncertain\b",
    r"cannot (be )?(say|tell|assess)",
    r"can't (be )?(say|tell|assess)",
    r"\bindeterminate\b",
)
# findings that no dataset here annotates; asserting them is unsupported
UNSUPPORTED_FINDINGS = (
    r"extra ?prostatic extension",
    r"\bepe\b",
    r"seminal vesicle invasion",
    r"lymph node",
    r"metasta",
    r"bone lesion",
)


@dataclass(frozen=True)
class Question:
    qid: str
    setting: str  # "patient_detection" | "lesion_characterization" | "anatomy_vqa"
    text: str
    choices: tuple[str, ...]  # allowed answers, lower case
    synonyms: dict = field(default_factory=dict, hash=False, compare=False)
    reference_field: str = ""  # where the reference answer comes from


def _choices_found(text: str, q: Question) -> list[tuple[int, str]]:
    found = []
    for choice in q.choices:
        words = [choice, *q.synonyms.get(choice, ())]
        for w in words:
            m = re.search(rf"(?<![a-z]){re.escape(w)}(?![a-z])", text)
            if m:
                found.append((m.start(), choice))
                break
    return sorted(found)


def _first_sentence(text: str) -> str:
    return re.split(r"[.!?;\n]", text, maxsplit=1)[0]


def parse_answer(response: str, q: Question) -> str | None:
    """The answer is read from the **first sentence** (the prompt asks for the
    answer first); if the first sentence has no allowed choice, the whole
    response is used. None if no choice or two different choices appear
    (ambiguous answer)."""
    text = response.lower()
    for part in (_first_sentence(text), text):
        distinct = {c for _, c in _choices_found(part, q)}
        if len(distinct) == 1:
            return distinct.pop()
        if len(distinct) > 1:
            return None
    return None


def _abstain_position(text: str) -> int | None:
    hits = [m.start() for p in ABSTAIN_PATTERNS if (m := re.search(p, text))]
    return min(hits) if hits else None


def score_response(response: str | None, q: Question, reference: str) -> dict:
    if reference not in q.choices:
        raise ValueError(f"{q.qid}: reference {reference!r} not in choices")
    text = (response or "").strip()
    unsupported = [p for p in UNSUPPORTED_FINDINGS if re.search(p, text.lower())]
    if not text:
        outcome, ans = "invalid", None
    else:
        # An abstention counts only if it comes before any answer
        # ("Unclear; possibly yes" = abstain, "Yes - unclear margins" = yes).
        low = text.lower()
        ans = parse_answer(text, q)
        found = _choices_found(low, q)
        abst = _abstain_position(low)
        if abst is not None and (ans is None or not found or abst < found[0][0]):
            outcome, ans = "abstain", None
        else:
            outcome = "invalid" if ans is None else ("correct" if ans == reference else "incorrect")
    return {
        "qid": q.qid,
        "outcome": outcome,
        "parsed": ans,
        "reference": reference,
        "unsupported_findings": unsupported,
    }


def summarize(scored: Sequence[dict]) -> dict:
    n = len(scored)
    c = Counter(s["outcome"] for s in scored)
    answered = c["correct"] + c["incorrect"]
    return {
        "n": n,
        **{o: c[o] for o in OUTCOMES},
        "accuracy_all": c["correct"] / n if n else float("nan"),  # abstain/invalid = wrong
        "accuracy_answered": c["correct"] / answered if answered else float("nan"),
        "abstain_rate": c["abstain"] / n if n else float("nan"),
        "invalid_rate": c["invalid"] / n if n else float("nan"),
        "responses_with_unsupported_findings": sum(bool(s["unsupported_findings"]) for s in scored),
    }
