# Drone Security Analyst Agent (prototype)

A docked drone patrols a fixed property. This prototype ingests **simulated telemetry + frame descriptions**, extracts structured
detections, **indexes every frame** (SQLite + FTS5), raises **real-time rule-based alerts**, and lets you **ask questions** about the footage.

```
Logs:    Blue Ford F150 spotted at Garage, 12:00.
Alert:   [HIGH] Person loitering at Main Gate, 00:01.
Query:   "Show all truck events" -> 8 events (09:15 ... 17:20)
```

## Quick start
Requires Python 3.10+ (no third-party runtime dependencies; SQLite must include FTS5, which is standard - a LIKE fallback exists).
```bash
git clone <your-repo> && cd drone-security-analyst
python -m venv .venv && source .venv/bin/activate     # optional
pip install -e ".[dev]"                               # installs pytest; or skip and use PYTHONPATH=src

python -m drone_analyst demo                          # full run + sample questions
python -m drone_analyst run                           # stream frames, print logs + alerts, build drone.db
python -m drone_analyst ask "How many times did the blue Ford enter?"
python -m drone_analyst chat                          # interactive follow-up questions
python -m drone_analyst run --scenario my_day.json    # custom scenario
```
(without `pip install -e .`, prefix commands with `PYTHONPATH=src`.)

Custom scenario format: `[{"time": "14:00", "location": "Garage", "description": "Person loitering at the garage."}]`
(locations: Main Gate, Driveway, Garage, Front Door, Backyard, Back Fence).

Tests: `python -m unittest discover -s tests -v` or `pytest`.

## Repo layout
| Path | Role |
|------|------|
| `src/drone_analyst/simulator.py` | Scripted day of telemetry + frame text (seeded, deterministic) |
| `analyzer.py` | Frame text -> `Detection`s (stand-in for a VLM; swappable interface) |
| `context.py` | Context management: recent window, dwell spans, per-day vehicle entries |
| `alerts.py` | Rules + `AlertEngine` with cooldown de-duplication |
| `index.py` | SQLite frame index, FTS5 search, time/object/zone queries |
| `pipeline.py` | Frame -> analyze -> index -> alert, with immediate callbacks |
| `agent.py` | Tools + offline question router + one-sentence summarizer |
| `langchain_tools.py` | Optional LangGraph/LLM wiring (untested here, needs API key) |
| `docs/` | Feature spec, architecture diagrams, testing notes, AI usage log |

## Design decisions (details in `docs/architecture.md`)
1. **Simulated frames as text** (as the brief allows). The analyzer interface isolates this, so real video + a VLM replaces only one class.
2. **Two views of each frame in the index**: structured detections (exact counts/filters) and raw text (FTS5) for open-ended search.
3. **Context manager separate from stateless rules** - dwell time and "entered twice today" need memory across frames; keeping it in one place makes rules trivial to test.
4. **Alert hygiene**: day/night-aware severity, cooldown per (rule, entity, zone), and rule precedence (a fence-climber gets one critical alert, not critical + night alert).
5. **Deterministic agent first, LLM optional**: tools are plain functions; the keyword router is testable offline; `langchain_tools.py` hands the same tools to an LLM.

## Swapping in a real VLM
Implement `analyze(frame) -> list[Detection]`: caption the frame with BLIP/LLaVA/Claude vision, then feed each caption sentence through
`analyzer.parse_sentence(frame, sentence)` (or ask the model for JSON matching `Detection`). For true frame-by-frame semantic search, embed
each caption (e.g. sentence-transformers) and store vectors in FAISS/Chroma/pgvector alongside the FTS table.

## Limitations (be upfront in your report)
* No real video; the analyzer only knows the simulator's vocabulary.
* No person re-identification (all people share the key `person`); vehicles are identified by colour+make+model, not plate.
* The question router is keyword-based; paraphrases outside its patterns fall back to text search.
* LangChain path not exercised by tests.

## AI tools used
See `docs/AI_USAGE_LOG.md` - **edit it to describe your own real workflow** before submitting.
