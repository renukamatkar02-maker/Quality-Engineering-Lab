# AI-QA Agent (Portfolio Project)

This tool generates structured API test cases (positive, negative, boundary, security) from a lightweight OpenAPI-like JSON spec.

## Why this is useful
- Expands test coverage quickly (shift-left)
- Produces consistent test design across endpoints
- Generates output artifacts for review (Markdown/JSON)
- Can be integrated into CI to auto-generate test scenarios per release

## How to run
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 ai_qa_agent.py --spec spec.json --out out
created a QA agent that reads an OpenAPI-like spec, validates it, generates risk-based test cases (negative/boundary/security), and exports them to Markdown/JSON and a JMeter-ready CSV for performance testing.

