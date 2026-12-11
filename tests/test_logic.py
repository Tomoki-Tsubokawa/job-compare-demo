import pandas as pd
import pytest

import logic


@pytest.fixture
def df():
    return pd.DataFrame(
        {
            "職業": ["A", "B", "C"],
            "分野": ["x", "x", "y"],
            "項目1": [5.0, 1.0, 3.0],
            "項目2": [2.0, 2.0, 4.0],
        }
    )


def test_item_columns(df):
    assert logic.item_columns(df) == ["項目1", "項目2"]


def test_compare_sorts_by_abs_difference(df):
    result = logic.compare(df, "A", "B")
    assert list(result["項目"]) == ["項目1", "項目2"]
    assert list(result["差"]) == [4.0, 0.0]
    assert list(result["より高い方"]) == ["A", "同じ"]
    assert list(result["差の順位"]) == [1, 2]


def test_similarity_same_job_is_100(df):
    assert logic.similarity(df, "A", "A") == 100.0


def test_similarity_range(df):
    s = logic.similarity(df, "A", "B")
    assert 0 <= s <= 100


def test_rank_by_item_with_field_filter(df):
    ranked = logic.rank_by_item(df, "項目1", "x")
    assert list(ranked["職業"]) == ["A", "B"]
    assert list(ranked["順位"]) == [1, 2]


def test_rank_ties_share_rank(df):
    ranked = logic.rank_by_item(df, "項目2")
    assert list(ranked["順位"]) == [1, 2, 2]


def test_real_csv_loads():
    data = logic.load_data()
    assert len(data) >= 2
    assert len(logic.item_columns(data)) >= 2


def test_duplicate_job_rejected(tmp_path):
    p = tmp_path / "dup.csv"
    p.write_text("職業,分野,項目1\nA,x,1\nA,x,2\n", encoding="utf-8")
    with pytest.raises(ValueError):
        logic.load_data(p)
