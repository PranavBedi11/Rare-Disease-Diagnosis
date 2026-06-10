import re
from difflib import SequenceMatcher

try:
    from unidecode import unidecode
except ImportError:  # pragma: no cover - fallback if dependency missing
    def unidecode(text):
        return text


def norm(text: str) -> str:
    """Normalize free-text symptom descriptions."""
    text = unidecode(text).lower()
    text = re.sub(r"[^a-z0-9\.\-/%%°c ]+", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


negation_re = re.compile(r"(?:no|denies|without) (fever|cough|nausea|headache)")


def check_negation(text: str) -> bool:
    return bool(negation_re.search(text.lower()))


temp_re = re.compile(r"(?:t|temp|temperature)[\s:]*([0-9]{2}(?:\.[0-9])?)[ ]?([cf])", re.I)


def map_temperature(text: str):
    m = temp_re.search(text)
    if not m:
        return None
    val = float(m.group(1))
    unit = m.group(2).lower()
    if unit == "f":
        val = (val - 32) * 5 / 9
    if val >= 38:
        return "fever"
    if val <= 35:
        return "hypothermia"
    return None


_sample_rows = [
    {"hpo_id": "HP:0001945", "term": "Fever", "synonyms": ["Pyrexia", "High temperature"]},
    {"hpo_id": "HP:0011133", "term": "Hypothermia", "synonyms": ["Low body temperature"]},
    {"hpo_id": "HP:0000642", "term": "Headache", "synonyms": ["Cephalalgia"]},
    {"hpo_id": "HP:0002013", "term": "Vomiting", "synonyms": ["Emesis"]},
    {"hpo_id": "HP:0002014", "term": "Nausea", "synonyms": ["Queasiness"]},
]

_kb_terms = {}
for row in _sample_rows:
    for label in [row["term"]] + row["synonyms"]:
        _kb_terms[norm(label)] = {"hpo_id": row["hpo_id"], "term": row["term"]}


def _best_match(mention_norm: str):
    best = None
    best_score = 0.0
    for label_norm, info in _kb_terms.items():
        score = SequenceMatcher(None, mention_norm, label_norm).ratio()
        if score > best_score:
            best_score = score
            best = info
    return best, best_score


def normalize_mention(mention: str, tau_accept: float = 0.85, tau_review: float = 0.60):
    raw = mention
    mention_norm = norm(mention)
    if check_negation(mention_norm):
        return {"mention": raw, "normalized_text": mention_norm, "decision": "review", "selected": None, "candidates": []}

    hint = map_temperature(mention_norm)
    if hint:
        mention_norm = hint

    top, score = _best_match(mention_norm)
    if not top:
        return {"mention": raw, "normalized_text": mention_norm, "decision": "clarify", "selected": None, "candidates": []}

    decision = "accept" if score >= tau_accept else "review" if score >= tau_review else "clarify"
    selected = {"hpo_id": top["hpo_id"], "term": top["term"], "score": score} if decision != "clarify" else None
    return {"mention": raw, "normalized_text": mention_norm, "decision": decision, "selected": selected, "candidates": []}


def normalize_batch(mentions):
    import pandas as pd
    rows = [normalize_mention(m) for m in mentions]
    data = []
    for r in rows:
        sel = r.get("selected") or {}
        data.append(
            {
                "mention": r["mention"],
                "decision": r["decision"],
                "hpo_id": sel.get("hpo_id"),
                "hpo_term": sel.get("term"),
                "score": sel.get("score"),
            }
        )
    return pd.DataFrame(data)
