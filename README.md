# 職種の適性くらべ（デモ）

**公開版: https://hoiko-job-compare-demo.streamlit.app/**

2つの職業を選ぶと、適性の項目ごとの数値・差の順位・どちらが高いかを一覧で表示する、Streamlit の Web アプリです。
「項目別ランキング」では、1つの項目で職業を順位づけし、分野で絞り込めます。スマートフォンでも見られます。

> **データについて**: `data/occupations.csv` は動作確認用のサンプル（架空の数値）です。実在の統計ではありません。

## 構成

| ファイル | 役割 |
|---|---|
| `app.py` | 画面（プルダウン、グラフ、表） |
| `logic.py` | 計算（比較、似ている度合い、順位づけ）。画面から切り離してある |
| `data/occupations.csv` | データ |
| `tests/` | 計算部分のテスト |

## 起動方法

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

ブラウザで http://localhost:8501 が開きます。

テスト: `pip install pytest` のあと `pytest`

## データの差し替え方法

1. `data/occupations.csv` を同じ形の CSV に置き換える（UTF-8）
   - 1列目 `職業`（重複なし）、2列目 `分野`
   - 3列目以降は数値の項目。列の数・名前は自由（自動で読み取ります）
2. アプリを再起動する（公開版は GitHub に push すると自動で反映）

計算方法を変えたいときは `logic.py` だけを直せば、画面はそのまま使えます。

## 公開方法（無料）

[Streamlit Community Cloud](https://streamlit.io/cloud) に GitHub でログインし、このリポジトリと `app.py` を選んで Deploy します。

## ライセンス

MIT
