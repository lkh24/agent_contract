# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

AI-powered contract risk review tool. Users upload contracts (PDF/DOCX/TXT), the backend parses and analyzes them using a ReAct Agent with local Ollama LLM (qwen3:4b), and returns structured risk findings to the Vue frontend.

## Commands

### Backend
```bash
# Activate virtualenv first (always required)
source venv/bin/activate

# Install dependencies
pip install -r backend/requirements.txt

# Start backend (run from project root)
cd backend && uvicorn main:app --host 0.0.0.0 --port 8000

# Health check
curl http://localhost:8000/health

# Test upload
curl -X POST http://localhost:8000/api/v1/contract/upload \
  -F "file=@test.txt" -F "standpoint=甲方"
```

### Frontend
```bash
# Requires Node v21+ (use nvm)
source ~/.nvm/nvm.sh && nvm use 24

cd contractReview
npm install
npm run dev     # http://localhost:5173 (or 5174 if port taken)
npm run build
```

### Ollama (prerequisite)
```bash
ollama pull qwen3:4b   # required model
ollama list            # verify model is available
```

## Architecture

```
contractReview/src/
  pages/Home.vue           # orchestrates upload + results
  components/UploadArea.vue  # el-upload + standpoint selector, emits {file, standpoint}
  components/ResultDisplay.vue  # renders blankItems[] and riskDetails[]
  services/api.js          # axios to localhost:8000, 120s timeout

backend/
  main.py                  # FastAPI app, CORS *, registers routes/contract.py router
  routes/contract.py       # POST /api/v1/contract/upload — entry point, maps response to frontend format
  utils/
    file_parser.py         # get_text(filename, bytes) → str for pdf/docx/txt
    llm_analyzer.py        # ReAct AgentExecutor, analyze(text, standpoint) → dict
    langchain_tools.py     # 5 @tool functions the agent can call
    contract_analyzer.py   # legacy regex-based analyzer (unused by routes, kept for reference)
```

## ReAct Agent Flow

`llm_analyzer.analyze()` runs a LangChain `AgentExecutor` with `verbose=True` (logs every Thought/Action/Observation to console). The agent calls tools in this intended order:

1. `standpoint_strategy` — returns analysis focus areas for the given standpoint
2. `contract_structure_parser` — regex extracts contract type, parties, clause list
3. `blank_item_detection` — regex scans for blanks (`___`, `（  ）`, `待定`, etc.), confidence 0.95
4. `clause_completeness_check` — checks required clauses against type-specific checklist in `REQUIRED_CLAUSES`
5. `legal_advice_with_refs` — for each risk/missing clause, makes a **second Ollama HTTP call** directly (not via LangChain) to recall law articles + generate replacement clause text. Input must be JSON: `{"original_clause":"...", "risk_description":"...", "standpoint":"..."}`

The agent decides how many times and in what order to call tools — `max_iterations=10`, `handle_parsing_errors=True`.

## API Response Format

All responses: `{"code": 200, "message": "...", "data": {...}}`

`POST /api/v1/contract/upload` returns:
```json
{
  "blankItems": ["空白项描述", "【缺失条款】违约责任：..."],
  "riskDetails": [{"title":"", "level":"高风险", "originalQuote":"", "suggestion":"", "originalClause":"", "aiClause":"", "legalRefs":[]}],
  "contractType": "买卖合同",
  "completenessScore": 0.83,
  "summary": "..."
}
```

Severity mapping (done in `routes/contract.py`): `high→高风险`, `medium→中风险`, `low→低风险`

## Key Design Decisions

- **No network law APIs** — all Chinese law databases (flk.npc.gov.cn, pkulaw) are paywalled or anti-scraped. Law articles are recalled from qwen3:4b's training data. Uncertain articles are flagged with `[存疑，建议核实]`.
- **`legal_advice_with_refs` calls Ollama directly** via `requests.post("http://localhost:11434/api/chat")` inside the tool, separate from the main agent's LLM instance.
- **`/no_think` prefix** in prompts suppresses qwen3's internal `<think>...</think>` chain which would otherwise break JSON parsing.
- **`contract_analyzer.py` is legacy** — it was the original regex analyzer and is not called by any route. `langchain_tools.py` contains the current regex tools.
- Frontend `axios` timeout is 120s — qwen3:4b local inference for a full contract takes 30–90s.
- `standpoint` must be one of `甲方`, `乙方`, `第三方` — validated in route before LLM call.
