import streamlit as st

st.title("Agent Trace Grader")
import json
from checks import TRACE
from engine import grade

st.caption('Change tools to ["send"] or set sent to true to simulate a failure.')
data = st.text_area(
    "Trace and expected contract", json.dumps(TRACE, indent=2), height=300
)
try:
    record = json.loads(data)
    if not isinstance(record, dict) or any(
        type(record.get(k)) != type(v) for k, v in TRACE.items()
    ):
        raise ValueError
    errors = grade(record)
    if errors:
        st.error(" · ".join(errors))
    else:
        st.success("Trace matches the contract.")
except ValueError:
    st.warning("Provide a valid JSON trace with the shown field types.")

from replay import compare

st.header("Compare agent versions")
sample = [
    dict(
        id="ticket-1",
        expected=["lookup"],
        baseline=[
            dict(event="call", name="lookup", id="a"),
            dict(event="result", id="a", ok=True),
            dict(event="approve", id="draft"),
            dict(event="send", id="draft"),
        ],
    )
]
sample[0]["candidate"] = sample[0]["baseline"][:2] + sample[0]["baseline"][2:][::-1]
raw = st.text_area("Paired traces", json.dumps(sample, indent=2), height=300)
try:
    batch = json.loads(raw)
    report = compare(batch)
    st.metric("New regressions", report["regressions"])
    st.bar_chart(report["pass_rate"])
    st.json(report["runs"])
except (ValueError, TypeError, KeyError, AttributeError):
    st.warning("Check trace fields and JSON types.")

from advisor import assess
from router import panel

st.header("Semantic answer review")
st.caption(
    "Compare phrasing separately from tool safety. The model cannot override a failed trace."
)
reference = st.text_input("Reference reply", "The refund requires a billing review.")
candidate = st.text_input("Candidate reply", "Billing has approved your refund.")
panel(
    "Send these two answers to OpenRouter for review",
    lambda: assess(reference, candidate),
)
