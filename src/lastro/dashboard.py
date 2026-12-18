"""Explore run artifacts locally with `streamlit run src/lastro/dashboard.py`."""

from pathlib import Path
from urllib.parse import urlsplit

import altair as alt
import pandas as pd
import streamlit as st

from lastro.engines import MockEngine
from lastro.langs import load_questions
from lastro.schema import EngineResponse


def load_run(name: str, data: bytes) -> list[EngineResponse]:
    responses: list[EngineResponse] = []
    for line_number, line in enumerate(data.decode("utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        try:
            responses.append(EngineResponse.model_validate_json(line))
        except ValueError as exc:
            raise ValueError(f"{name}:{line_number}: {exc}") from exc
    if not responses:
        raise ValueError(f"{name}: no responses found")
    return responses


MEASURES = ("Sentences", "Unique sources", "Citation pairs", "Coverage (%)")
COLORS = ["#377b80", "#be533b", "#784879", "#b88428", "#506a9a"]


def show_dashboard() -> None:
    st.set_page_config(page_title="Lastro · Run explorer", layout="wide")
    st.title("Lastro · Citation explorer")
    uploads = st.sidebar.file_uploader("Run files", type="jsonl", accept_multiple_files=True)
    demo = st.sidebar.checkbox("Show offline demo", value=not uploads, disabled=bool(uploads))
    runs = []
    if uploads:
        for number, upload in enumerate(uploads, 1):
            try:
                runs.append((f"{number} · {upload.name}", load_run(upload.name, upload.getvalue())))
            except ValueError as exc:
                st.error(str(exc))
    elif demo:
        mock = MockEngine()
        root = Path(__file__).resolve().parents[2] / "langs"
        for lang in ("en", "es", "pt"):
            runs.append((f"Demo · {lang}", [mock.answer(q) for q in load_questions(root, lang)]))
    if not runs:
        st.info("Load JSONL run files to compare answers.")
        return

    responses: list[EngineResponse] = []
    rows = []
    for run_name, run in runs:
        for response in run:
            question = response.question
            responses.append(response)
            cited = sum(bool(sentence.citation_indexes) for sentence in response.sentences)
            total = len(response.sentences)
            rows.append(
                {
                    "Run": run_name,
                    "Language": question.lang if question else "Unknown",
                    "Engine": response.engine,
                    "Model": response.model,
                    "Parallel ID": question.parallel_id if question else None,
                    "Topic": question.topic if question else None,
                    "Locality": str(question.locality) if question else None,
                    "Question ID": response.question_id,
                    "Sentences": total,
                    "Cited sentences": cited,
                    "Unique sources": len({citation.url for citation in response.citations}),
                    "Citation pairs": sum(len(set(s.citation_indexes)) for s in response.sentences),
                    "Coverage (%)": 100 * cited / total if total else None,
                }
            )
    table = pd.DataFrame(rows)
    if (table["Engine"] == "mock").any():
        st.warning("Synthetic answers are present. Use API runs and source judgments for research.")
    language_scale = alt.Scale(domain=sorted(table["Language"].unique()), range=COLORS)
    for column in ("Language", "Model", "Topic", "Locality", "Parallel ID", "Run"):
        options = sorted(table[column].dropna().unique())
        if len(options) > 1:
            selected = st.sidebar.multiselect(column, options)
            if selected:
                table = table[table[column].isin(selected)]
    if table.empty:
        st.info("No responses match the filters.")
        return

    x = st.sidebar.selectbox("Horizontal measure", MEASURES, index=1)
    y = st.sidebar.selectbox("Vertical measure", MEASURES, index=3)
    cards = st.container()
    st.subheader("Compare answers")
    st.caption("Each point is an answer. Drag a rectangle to update the summaries below.")
    brush = alt.selection_interval(name="answers")

    def axis(column: str, channel: type[alt.X] | type[alt.Y]) -> alt.X | alt.Y:
        scale = alt.Scale(domain=[0, 100]) if column == "Coverage (%)" else alt.Scale(zero=True)
        return channel(f"{column}:Q", scale=scale)

    # Group coincident points within a language so their size shows how many answers they represent.
    coordinates = table.dropna(subset=[x, y])
    fields = list(dict.fromkeys([x, y, "Language"]))
    points = coordinates.groupby(fields, as_index=False).size().rename(columns={"size": "Answers"})
    scatter = (
        alt.Chart(points)
        .mark_circle(opacity=0.75, stroke="white", strokeWidth=0.6)
        .encode(
            x=axis(x, alt.X),
            y=axis(y, alt.Y),
            color=alt.condition(
                brush, alt.Color("Language:N", scale=language_scale), alt.value("#c5c3bf")
            ),
            size=alt.Size("Answers:Q", scale=alt.Scale(range=[90, 480]), legend=None),
            tooltip=["Language:N", "Answers:Q", *[f"{field}:Q" for field in dict.fromkeys([x, y])]],
        )
        .add_params(brush)
        .properties(height=330)
    )
    selection = st.altair_chart(
        scatter,
        width="stretch",
        key=f"answers:{x}:{y}",
        on_select="rerun",
        selection_mode="answers",
    )
    bounds = selection.selection.get("answers", {})
    for column, channel in ((x, "x"), (y, "y")):
        interval = bounds.get(column, bounds.get(channel))
        if interval:
            table = table[table[column].between(*interval)]
    if table.empty:
        st.info("No answers in the selected area.")
        return

    cited = int(table["Cited sentences"].sum())
    sentences = int(table["Sentences"].sum())
    sources = {citation.url for index in table.index for citation in responses[index].citations}
    with cards:
        metrics = st.columns(4)
        metrics[0].metric("Answers", len(table), border=True)
        metrics[1].metric("Cited sentences", f"{cited} / {sentences}", border=True)
        metrics[2].metric(
            "Citation coverage", f"{cited / sentences:.1%}" if sentences else "—", border=True
        )
        metrics[3].metric("Unique sources", len(sources), border=True)

    distribution, by_language = st.columns([3, 2])
    with distribution:
        st.subheader("Coverage distribution")
        histogram = (
            alt.Chart(table.dropna(subset=["Coverage (%)"]))
            .mark_bar(color=COLORS[0])
            .encode(
                x=alt.X(
                    "Coverage (%):Q",
                    bin=alt.Bin(step=10, extent=[0, 100]),
                    scale=alt.Scale(domain=[0, 100]),
                ),
                y=alt.Y("count():Q", title="Answers"),
                tooltip=[alt.Tooltip("count():Q", title="Answers")],
            )
            .properties(height=200)
        )
        st.altair_chart(histogram, width="stretch")
    with by_language:
        st.subheader("Coverage by language")
        summary = table.groupby("Language", as_index=False).agg(
            Sentences=("Sentences", "sum"), Cited=("Cited sentences", "sum")
        )
        summary["Coverage (%)"] = (100 * summary["Cited"] / summary["Sentences"]).round(1)
        comparison = (
            alt.Chart(summary.dropna(subset=["Coverage (%)"]))
            .mark_bar()
            .encode(
                y=alt.Y("Language:N", title=None),
                x=alt.X("Coverage (%):Q", scale=alt.Scale(domain=[0, 100])),
                color=alt.Color("Language:N", scale=language_scale, legend=None),
                tooltip=["Language:N", "Coverage (%):Q", "Cited:Q", "Sentences:Q"],
            )
            .properties(height=200)
        )
        st.altair_chart(comparison, width="stretch")

    st.caption(
        "Coverage is the share of sentences with citations. Support requires source judgments."
    )
    with st.expander("Answer data"):
        st.dataframe(table, hide_index=True)

    st.subheader("Inspect an answer")
    selected_index = st.selectbox(
        "Answer",
        table.index,
        format_func=lambda index: f"{table.at[index, 'Run']} / {responses[index].question_id}",
    )
    response = responses[selected_index]
    if response.question:
        st.text(response.question.text)
    st.caption(f"{response.engine} · {response.model} · {response.queried_at.isoformat()}")
    with st.expander("Raw answer"):
        st.text(response.answer)
    sources = {citation.index: citation for citation in response.citations}
    for sentence in response.sentences:
        st.text(f"{sentence.index + 1}. {sentence.text}")
        for index in dict.fromkeys(sentence.citation_indexes):
            source = sources[index]
            try:
                link = urlsplit(source.url)
            except ValueError:
                link = None
            if link and link.scheme in {"http", "https"} and link.netloc:
                st.link_button(source.title or source.url, source.url)
            else:
                st.text(source.url)


if __name__ == "__main__":
    show_dashboard()
