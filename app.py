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
