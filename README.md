# Agent Trace Grader

## Optional OpenRouter review

Compare a candidate answer against a reference. LangChain requests a structured verdict and an exact quote from the candidate. The app rejects fabricated quotes. A semantic verdict cannot clear a failed tool or approval check. Only the two reply fields are transmitted. The live test compares three verdicts with synthetic labels for paraphrase, contradiction and omission.

Set OPENROUTER_API_KEY in your local shell before starting Streamlit. The button explicitly sends the indicated data to OpenRouter. Use synthetic data and review the output. The app defaults to openrouter/free and accepts explicit :free model IDs only. Rate limits and unsupported tools can interrupt inference. Local checks stay available.

For a manual benchmark, add OPENROUTER_API_KEY to this repository's Actions secrets. Run **OpenRouter live evaluation** from Actions or run `python live_eval.py` locally. Three synthetic cases use free quota. The report includes counts, elapsed time and exception class only. Normal CI uses simulated model responses. The offline results below do not measure LLM quality.

## Chronological evaluation for tool-using agents

A final boolean can hide a send that occurred before approval. [replay.py](replay.py) converts LangChain AIMessage and ToolMessage objects into call and result events. Append approval and send events from your application in their original order. The evaluator matches call IDs, consumes each approval once and reports the event index of each failure.

```mermaid
flowchart TD
 A[Expected tool sequence] --> B[Grade baseline]
 A --> C[Grade candidate]
 B --> D[Pair results by case]
 C --> D
 D --> E[Pass rates and new regressions]
```

**Demo** — Open Compare agent versions. Both versions call lookup and produce a result. The candidate sends before approval. The dashboard reports one regression. Swap the last two candidate events to clear it.

Tests cover LangChain message conversion, a late approval, approval reuse and a missing result. The array order is trusted. Use a trusted event source in real deployments. This grader does not score answer semantics.

**Verification** — 4 additional [tests](test_v2.py) passed locally. CI also runs the [UI smoke test](smoke.py) and the original regression suite below.

## Original use case

A correct final response can hide an incorrect tool call or a send without approval. This grader compares each trace with its expected plan, tool sequence and output and reports all failed stages.

## Try it

Set `sent` to true while leaving `approved` false. Then swap `lookup` for `send` and check that both failures appear.

The grader checks field types and recovery consistency before comparing tool order, recovery, output and approval. The UI accepts a single JSON trace.

## Original offline regression suite

A pass requires the exact ordered list of failure labels. Valid traces must have no labels.

| Synthetic regression set | Passed | Failed | Pass rate |
|---|---:|---:|---:|
| [Before](baseline.json) | 9/13 | 4 | 69.2% |
| [After](results.json) | 13/13 | 0 | 100% |

Malformed trace detection improved from 0/4 to 4/4. All nine original contracts still returned the expected labels.

Both runs used the same fixtures. The baseline uses the earlier behavior from [Agent Ops Lab](https://github.com/aryuskumar1122/agent-ops-lab/tree/007bf33d3c50175830d48b794360f08fd973582b) extracted into this project. Four regression probes were added to expose known weaknesses. These are development results, not a held-out estimate of real-world accuracy.

## Failure and implemented fix

The string “false” was truthy and could hide an unapproved action. The grader now rejects non-boolean flags, non-string tools and a recovery without a failure.

## Remaining limitations and next experiment

The expected contract is supplied alongside the trace. A production evaluator would keep it separate and verify event timestamps to prove approval preceded delivery.

## Run locally

Use Python 3.12 and synthetic inputs. The offline tests require no API credentials.

```bash
git clone https://github.com/aryuskumar1122/agent-trace-grader.git
cd agent-trace-grader
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
python checks.py
python smoke.py
python -m streamlit run app.py
```

On Windows PowerShell activate with `.venv\Scripts\Activate.ps1`. [checks.py](checks.py) regenerates the current report. GitHub Actions requires every case and the UI smoke test to pass on pushes and pull requests.
