<<<<<<< HEAD
# BuzzBoard Zylo Multi-Agent Screening Prototype

This project implements the Zylo pipeline described in the screening task:
Business Brief -> Positioning Agent -> Copy Agent -> CTA Agent -> Evaluation.

It uses FastAPI for an API and LangGraph for agent-to-agent orchestration.

## Setup

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env   # Windows
# cp .env.example .env   # macOS/Linux
```

Put your own Groq API key in `.env` (`GROQ_API_KEY`). This project uses Groq's
OpenAI-compatible endpoint with `openai/gpt-oss-120b`.

## Run API

```bash
python -m app.main
```

Open http://localhost:8050/docs

## API

POST `/generate`

Input:
```json
{
  "business_name": "Northgate Auto Body",
  "industry": "Auto collision repair",
  "location": "Sacramento, CA",
  "usp": "Family-owned, works with all major insurance carriers, 48-hour estimates",
  "audience": "vehicle owners after accidents",
  "existing_customers_say": "no runaround, fast estimates"
}
```

The response contains the three agent outputs and evaluation.

## Dataset evaluation

Place the supplied `eval_set_variantA.jsonl` in the project root, then run:

```bash
python eval_runner.py --input eval_set_variantA.jsonl --output reports/evaluation_report.json
```

The runner evaluates both the original pipeline's outputs (`before`) and this
project's fixed pipeline (`after`) against the same harness, for all 20
examples, and writes a full before/after comparison to the report file. It
also prints aggregate scores and a SHIP/NO_SHIP count for each side.

If interrupted (e.g. by a network error), rerunning the same command resumes
from the existing report and only reprocesses examples that previously failed.

## Important

The evaluation scores are a prototype. See `eval_design.md` for the scoring
rationale, metric definitions, and the SHIP/NO_SHIP threshold, and `fix.md`
for before/after results on the dataset.
=======
# codeforge
Finds code-level issues: bugs, code smells, unused or undefined variables, security risks
>>>>>>> a64d582ff45c3e9bba49835a00139f46be153245
