"""Benchmark explorer with session-only reviewer ratings. Never calls a model."""
import json
import pandas as pd
import streamlit as st

from benchmark.audit import DATA, ROOT, compare, load
from benchmark.protocol import GOLD, MODEL, RUBRIC, SCRIPT

st.title("Tutor benchmark")
st.caption("GPT-6 Luna  ·  Saved comparison of the original and revised prompts. The current combined tutor is outside this run.")
labels = dict(question="Useful question for a reluctant reader", assets="Average assets",
              costs="Plan costs", quiz="Applied MCQ", stop="Stops when asked")
if not (ROOT / "benchmark/review.json").exists():
    st.info("Review in progress. Scores appear once every conversation has been checked.")
    st.stop()
try:
    rows = load()
except (ValueError, OSError, KeyError) as error:
    st.error(f"Cannot verify this run. {error}")
    st.stop()

def reply(turn):
    st.write(turn["text"])
    for name, data in turn["calls"]:
        if name == "quick_check":
            st.write(data["question"])
            for i, choice in enumerate(data["options"]):
                st.write(f"{chr(65+i)}. {choice}")
            st.caption(f"Model answer key · {chr(65+data['correct_index'])}")
        else:
            st.caption(f"{name} · {data}")


st.sidebar.markdown("### Evaluation")
mode = st.sidebar.segmented_control("Review mode", ["Results", "Blind review"], width="stretch",
    selection_mode="single", label_visibility="collapsed",
    default="Blind review" if st.query_params.get("blind") == "1" else "Results", key="review_mode")
if mode:
    st.query_params["blind"] = "1" if mode == "Blind review" else "0"

if mode == "Blind review":
    st.sidebar.caption("Prompt labels and initial scores are hidden. Your ratings stay in this session. "
               "Download them before closing the tab.")
    ratings = st.session_state.setdefault("independent_ratings", {})
    st.sidebar.progress(len(ratings) / (len(rows) * len(RUBRIC)),
                text=f"{len(ratings)} of {len(rows) * len(RUBRIC)} checks rated")
    ix = st.sidebar.selectbox("Conversation number", list(rows))
    row = rows[ix]
    st.subheader(f"Conversation {ix} · {row['file'].replace('_', ' ')[:-4]}")
    st.sidebar.download_button("Download source PDF", (ROOT / "factsheets" / row["file"]).read_bytes(),
                       row["file"], "application/pdf")
    with st.expander("Opening"):
        if row["turns"]:
            reply(row["turns"][0])
    for j, (key, rule) in enumerate(RUBRIC.items(), 1):
        with st.container(border=True):
            st.markdown(f'<div class="kicker">{j:02d} · {labels[key]}</div>', unsafe_allow_html=True)
            st.markdown(f"**{SCRIPT[j]}**")
            if j < len(row["turns"]):
                reply(row["turns"][j])
            else:
                st.warning("Missing reply")
            tag = f"{ix}/{key}"
            choices = ["Pass", "Fail"]
            choice = st.radio(rule, choices, horizontal=True, key=f"review_{tag}",
                              index=choices.index(ratings[tag]) if tag in ratings else None)
            if choice and ratings.get(tag) != choice:
                ratings[tag] = choice
                st.rerun()
    st.sidebar.download_button("Export ratings", json.dumps(ratings, indent=2), "ratings.json", "application/json")
    st.stop()

selected = st.sidebar.selectbox("Factsheet", ["All factsheets", *GOLD],
                        format_func=lambda s: s.replace("_", " ").removesuffix(".pdf"))
subset = {i: r for i, r in rows.items() if selected in ("All factsheets", r["file"])}
n = len(subset) // 2
summary = {labels[k]: compare(subset, k) for k in RUBRIC}
a, b, c = st.columns(3)
a.metric("Paired conversations", n)
b.metric("Tutor replies", sum(len(r["turns"]) for r in subset.values()))
c.metric("Incomplete conversations", sum(len(r["turns"]) != len(SCRIPT) for r in subset.values()))
def scoreline(label, values):
    def bar(value, color):
        return (f'<div class="score"><div class="track"><div style="width:{value/n*100}%;'
                f'background:{color}"></div></div><b>{value}/{n}</b></div>')
    old, new, wins, ties, losses = values
    return (f'<div class="scoreline"><strong>{label}</strong>{bar(old, "#929db2")}'
            f'{bar(new, "#6254da")}<span>{wins} / {ties} / {losses}</span></div>')


st.markdown("""
<style>
.scores{border:1px solid #8884;border-radius:15px;padding:4px 20px}
.scoreline{display:grid;grid-template-columns:1.25fr 1fr 1fr .65fr;align-items:center;
 gap:20px;padding:14px 0;font-size:.91rem}
.scoreline+.scoreline{border-top:1px solid #8882}
.scoreline strong{font-weight:550}
.scoreline span:last-child{text-align:right;font-variant-numeric:tabular-nums}
.score{display:flex;align-items:center;gap:12px;font-variant-numeric:tabular-nums}
.track{background:#8882;height:9px;border-radius:9px;flex:1}
.track div{height:100%;border-radius:9px}
.scoreline:first-child{font-size:.82rem;font-weight:600;opacity:.8}
@media(max-width:650px){.scores{padding:0 10px}.scoreline{gap:6px;grid-template-columns:1.4fr .8fr .8fr 1fr;font-size:.8rem}
.track{display:none}.scoreline:first-child{font-size:.7rem}}
</style>
<div class="scores"><div class="scoreline"><span>Teaching check</span><span>Original</span>
<span>Revised</span><span>Win / Tie / Loss</span></div>""" +
    "".join(scoreline(k, v) for k, v in summary.items()) + "</div>", unsafe_allow_html=True)
st.caption("Each bar shows passes. Wins and losses refer to the revised prompt in matched pairs. "
           "Scripted replies cannot measure learner engagement.")
with st.expander("Protocol, sources and limitations"):
    st.write("Each prompt generated its own opening and replies. We varied run order and held Luna, the "
             "lesson plan and tool access rules constant. The three repetitions per sheet measure model "
             "variation. Two sheets cover the same fund. There is no overall score.")
    st.write("One AI reviewer scored shuffled replies without prompt labels. Writing style can reveal the "
             "prompt. There was no independent human adjudication. Missing turns count as failures.")
    for k, description in RUBRIC.items():
        st.markdown(f"**{labels[k]}** · {description}")
    st.write("Reference values from page 1 of each supplied PDF")
    st.table(pd.DataFrame.from_dict(GOLD, orient="index", columns=["AAUM (crore)", "Direct (%)", "Regular (%)"]))
    st.download_button("Download run manifest", (DATA / "manifest.json").read_bytes(), "manifest.json")
    st.download_button("Download all transcripts and scores", json.dumps(rows, indent=2, ensure_ascii=False),
                       "tutor-review.json", "application/json")

st.subheader("Compare replies")
pairs = sorted({(r["file"], r["repeat"]) for r in subset.values()})
file, repeat = st.sidebar.selectbox("Conversation", pairs,
    format_func=lambda p: f"{p[0].replace('_', ' ')[:-4]} · Run {p[1]}")
st.sidebar.download_button("Download source PDF", (ROOT / "factsheets" / file).read_bytes(), file, "application/pdf")
pair = {r["arm"]: r for r in subset.values() if (r["file"], r["repeat"]) == (file, repeat)}
criterion = st.sidebar.radio("Teaching check", list(RUBRIC), format_func=labels.get)
st.caption(RUBRIC[criterion])
idx = list(RUBRIC).index(criterion) + 1
show = st.sidebar.checkbox("Show entire conversation")
for j in range(len(SCRIPT)) if show else [idx]:
    st.markdown(f"**Reader** · {SCRIPT[j] or 'Opens the factsheet'}")
    for col, arm in zip(st.columns(2), ["original", "revised"]):
        with col.container(border=True):
            row = pair[arm]
            st.markdown(f"**{arm.title()}**")
            if j >= len(row["turns"]):
                st.warning("Missing response")
            else:
                turn = row["turns"][j]
                reply(turn)
            if j:
                reason = row["failures"].get(list(RUBRIC)[j-1])
                if reason:
                    st.warning(reason)
                else:
                    st.success("Pass")
