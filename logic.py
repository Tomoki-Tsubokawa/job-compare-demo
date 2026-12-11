"""計算ロジック。画面（app.py）から切り離しておき、差し替えやテストをしやすくする。"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).parent / "data" / "occupations.csv"
KEY_COLUMNS = ["職業", "分野"]


def load_data(path: Path = DATA_PATH) -> pd.DataFrame:
    df = pd.read_csv(path, encoding="utf-8")
    missing = [c for c in KEY_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"CSVに必要な列がありません: {missing}")
    if df["職業"].duplicated().any():
        raise ValueError("CSVの「職業」に重複があります")
    return df


def item_columns(df: pd.DataFrame) -> list[str]:
    """数値の項目（適性の列）。職業・分野以外の数値列すべて。"""
    return [c for c in df.columns if c not in KEY_COLUMNS and pd.api.types.is_numeric_dtype(df[c])]


def compare(df: pd.DataFrame, job_a: str, job_b: str) -> pd.DataFrame:
    """2つの職業を項目ごとに比べる。差が大きい順に並べる。"""
    items = item_columns(df)
    a = df.set_index("職業").loc[job_a, items].astype(float)
    b = df.set_index("職業").loc[job_b, items].astype(float)
    result = pd.DataFrame({"項目": items, job_a: a.values, job_b: b.values})
    result["差"] = (result[job_a] - result[job_b]).round(2)
    result["より高い方"] = result["差"].apply(
        lambda d: job_a if d > 0 else (job_b if d < 0 else "同じ")
    )
    result = result.reindex(result["差"].abs().sort_values(ascending=False).index)
    result.insert(0, "差の順位", range(1, len(result) + 1))
    return result.reset_index(drop=True)


def similarity(df: pd.DataFrame, job_a: str, job_b: str) -> float:
    """2つの職業の似ている度合い（0〜100）。項目ごとの差の平均から出す。"""
    items = item_columns(df)
    values = df.set_index("職業").loc[[job_a, job_b], items].astype(float)
    lo = df[items].min().min()
    hi = df[items].max().max()
    mean_diff = (values.iloc[0] - values.iloc[1]).abs().mean()
    return round(100 * (1 - mean_diff / (hi - lo)), 1)


def rank_by_item(df: pd.DataFrame, item: str, field: str | None = None) -> pd.DataFrame:
    """1つの項目で職業を順位づけする。分野で絞り込める。"""
    target = df if not field or field == "すべて" else df[df["分野"] == field]
    ranked = target[["職業", "分野", item]].sort_values(item, ascending=False).reset_index(drop=True)
    ranked.insert(0, "順位", ranked[item].rank(ascending=False, method="min").astype(int))
    return ranked
