import pandas as pd
from slm_normalizer import norm, normalize_mention, normalize_batch


def test_norm_cases():
    cases = {
        "fever": "fever",
        "high temperature": "high temperature",
        "T 39.1C": "t 39.1c",
        "pyrexia": "pyrexia",
        "headache": "headache",
        "cephalalgia": "cephalalgia",
        "bad headache": "bad headache",
        "n/v": "n/v",
        "no fever": "no fever",
    }
    for raw, expected in cases.items():
        assert norm(raw) == expected


def test_normalize_mention_cases():
    expected = [
        ("fever", "accept", "HP:0001945"),
        ("high temperature", "accept", "HP:0001945"),
        ("T 39.1C", "accept", "HP:0001945"),
        ("pyrexia", "accept", "HP:0001945"),
        ("headache", "accept", "HP:0000642"),
        ("cephalalgia", "accept", "HP:0000642"),
        ("bad headache", "review", "HP:0000642"),
        ("n/v", "clarify", None),
        ("no fever", "review", None),
    ]
    for mention, decision, hpo_id in expected:
        result = normalize_mention(mention)
        assert result["decision"] == decision
        if hpo_id:
            assert result["selected"]["hpo_id"] == hpo_id
        else:
            assert result["selected"] is None


def test_normalize_batch_dataframe():
    mentions = ["fever", "bad headache", "n/v"]
    df = normalize_batch(mentions)
    assert isinstance(df, pd.DataFrame)
    assert list(df["mention"]) == mentions
    assert df.loc[df.mention == "fever", "decision"].iloc[0] == "accept"
    assert df.loc[df.mention == "bad headache", "decision"].iloc[0] == "review"
    assert df.loc[df.mention == "n/v", "decision"].iloc[0] == "clarify"
