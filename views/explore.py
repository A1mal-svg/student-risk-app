import streamlit as st
from helpers import bar_chart, load_clean_data

df = load_clean_data()

st.title("Explore the data")
st.write("Use the filters to compare groups of students. Every chart shows the share who dropped out.")

left, right = st.columns(2)
fields = left.multiselect("Field of study (empty means all)", sorted(df["field"].unique()))
ages = right.slider("Age when enrolled", 17, 70, (17, 70))
if fields:
    df = df[df["field"].isin(fields)]
df = df[df["age"].between(*ages)]

if df.empty:
    st.warning("No students match these filters.")
    st.stop()

boxes = st.columns(3)
boxes[0].metric("Students", f"{len(df):,}", border=True)
boxes[1].metric("Dropped out", f"{df['dropout'].mean():.0%}", border=True)
boxes[2].metric("Average subjects passed", f"{df['subjects_passed'].mean():.1f}", border=True)


def dropout_chart(title, groups, height=200, sort=False):
    """Show the dropout rate for each group."""
    st.subheader(title)
    table = df.groupby(groups)["dropout"].agg(["mean", "size"])
    if sort:
        table = table.sort_values("mean")
    rate = table["mean"] * 100
    text = [f"{r:.0f}% of {n}" for r, n in zip(rate, table["size"])]
    bar_chart(rate, "Students who dropped out (%)", text, height=height)


left, right = st.columns(2, gap="large")
with left:
    dropout_chart("Tuition fees", df["fees_paid"].map({1: "Paid", 0: "Not paid"}))
with right:
    dropout_chart("Scholarship", df["scholarship"].map({1: "Has one", 0: "Does not"}))
with left:
    age_group = df["age"].apply(lambda a: "17-20" if a <= 20 else "21-25" if a <= 25
                                else "26-35" if a <= 35 else "36+")
    dropout_chart("Age", age_group, 260)
with right:
    share = df["subjects_passed"] / df["subjects_enrolled"]
    passed = share.apply(lambda s: "1. None" if s == 0 else "2. Under half" if s < 0.5
                         else "3. Half or more" if s < 1 else "4. All")
    dropout_chart("Subjects passed", passed, 260)

dropout_chart("Field of study", df["field"], 340, sort=True)
st.caption("Be careful with small groups: a percentage from a few students can change a lot.")

with st.expander("See the rows"):
    st.dataframe(df, hide_index=True)
