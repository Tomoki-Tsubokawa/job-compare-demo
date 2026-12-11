"""職種の適性くらべ（デモ）。画面だけを担当し、計算は logic.py に任せる。"""
import altair as alt
import pandas as pd
import streamlit as st

import logic

st.set_page_config(page_title="職種の適性くらべ（デモ）", page_icon="📊", layout="centered")


@st.cache_data
def get_data() -> pd.DataFrame:
    return logic.load_data()


df = get_data()
jobs = df["職業"].tolist()
items = logic.item_columns(df)

st.title("職種の適性くらべ")
st.caption("※ デモ用のサンプルデータ（架空の数値）です。CSVを差し替えると、実際のデータで動きます。")

tab_compare, tab_rank = st.tabs(["2つの職業を比べる", "項目別ランキング"])

with tab_compare:
    col1, col2 = st.columns(2)
    job_a = col1.selectbox("職業A", jobs, index=0)
    job_b = col2.selectbox("職業B", jobs, index=1 if len(jobs) > 1 else 0)

    if job_a == job_b:
        st.info("別々の職業を選ぶと、違いが表示されます。")

    result = logic.compare(df, job_a, job_b)
    sim = logic.similarity(df, job_a, job_b)
    a_wins = int((result["差"] > 0).sum())
    b_wins = int((result["差"] < 0).sum())

    m1, m2, m3 = st.columns(3)
    m1.metric("似ている度合い", f"{sim}")
    m2.metric(f"{job_a}が高い項目", f"{a_wins}")
    m3.metric(f"{job_b}が高い項目", f"{b_wins}")

    st.subheader("項目ごとの数値")
    selected = [job_a] if job_a == job_b else [job_a, job_b]
    long = result.melt(id_vars="項目", value_vars=selected, var_name="職業", value_name="数値")
    chart = (
        alt.Chart(long)
        .mark_bar()
        .encode(
            y=alt.Y("項目:N", sort=items, title=None),
            yOffset=alt.YOffset("職業:N", sort=selected),
            x=alt.X("数値:Q", scale=alt.Scale(domain=[0, 5]), title=None),
            color=alt.Color(
                "職業:N",
                sort=selected,
                scale=alt.Scale(domain=selected, range=["#1f5fbf", "#f08a24"][: len(selected)]),
                legend=alt.Legend(orient="top", title=None, columns=1, labelLimit=0),
            ),
            tooltip=["職業", "項目", alt.Tooltip("数値:Q", format=".1f")],
        )
        .properties(height=40 * len(items))
    )
    st.altair_chart(chart, use_container_width=True)

    st.subheader("違いが大きい順")
    st.dataframe(
        result,
        hide_index=True,
        use_container_width=True,
        column_config={
            job_a: st.column_config.NumberColumn(format="%.1f"),
            job_b: st.column_config.NumberColumn(format="%.1f"),
            "差": st.column_config.NumberColumn(format="%+.1f"),
        },
    )

    if job_a != job_b:
        top = result.iloc[0]
        st.write(
            f"いちばん差が大きいのは **{top['項目']}** です"
            f"（{top['より高い方']}のほうが {abs(top['差']):.1f} 高い）。"
        )

with tab_rank:
    col1, col2 = st.columns(2)
    item = col1.selectbox("項目", items)
    field = col2.selectbox("分野", ["すべて"] + sorted(df["分野"].unique().tolist()))

    ranked = logic.rank_by_item(df, item, field)
    st.subheader(f"{item}の高い職業")
    st.dataframe(
        ranked,
        hide_index=True,
        use_container_width=True,
        column_config={
            "順位": st.column_config.NumberColumn(width=45),
            "職業": st.column_config.TextColumn(width=115),
            "分野": st.column_config.TextColumn(width=80),
            item: st.column_config.ProgressColumn(
                "数値", min_value=0.0, max_value=5.0, format="%.1f", width=90
            ),
        },
    )
