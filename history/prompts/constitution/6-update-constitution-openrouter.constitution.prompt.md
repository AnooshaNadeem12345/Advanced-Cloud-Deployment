---
id: 6
title: Update Constitution for OpenRouter Provider
stage: constitution
date: 2026-04-07
surface: agent
model: qwen-code
feature: 004-ai-chatbot
branch: 004-ai-chatbot
user: Admin
command: /sp.constitution
labels: ["constitution", "openrouter", "phase-iii", "ai-chatbot", "provider-override"]
links:
  spec: specs/004-ai-chatbot/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - N/A
---

## Prompt

/sp.constitution update : ## Phase III Override: OpenRouter
- Use OpenRouter instead of OpenAI directly
- OpenAI Agents SDK configured with custom base_url
- Model: openrouter/auto or specific model (e.g. anthropic/claude-3.5-sonnet)
- OPENROUTER_API_KEY from env (already set)
- Never use openai.api_key directly — always use AsyncOpenAI client with base_url

## Response snapshot

Updated constitution from v2.0.0 → v2.1.0 (PATCH bump — provider configuration change, no principle removals or additions).

**Modified Principle VII**: Added OpenRouter-specific details — `AsyncOpenAI` client with `base_url="https://openrouter.ai/api/v1"`, `OPENROUTER_API_KEY` from env, `OPENROUTER_MODEL` env var for model selection, explicit prohibition of `openai.api_key` direct usage.

**Updated AI / Agent Layer section**: Replaced `OPENAI_API_KEY` with `OPENROUTER_API_KEY`, added `OPENROUTER_MODEL`, documented `set_default_openai_client(client)` requirement, specified `AsyncOpenAI(base_url="https://openrouter.ai/api/v1")` pattern.

**Updated Phase III Hard Rules**: Added "OpenRouter client init before any agent call; OPENROUTER_API_KEY from env only; never use openai.api_key directly."

Templates reviewed — no changes needed as Constitution Check gates remain unchanged.

## Outcome

- ✅ Impact: Constitution now mandates OpenRouter as the exclusive LLM provider for Phase III, preventing direct OpenAI API key usage
- 🧪 Tests: N/A (constitution document)
- 📁 Files: Modified `.specify/memory/constitution.md` (v2.0.0 → v2.1.0)
- 🔁 Next prompts: Proceed with `/sp.implement` — all tasks now use OpenRouter client configuration
- 🧠 Reflection: PATCH version bump justified — this is a configuration redirect, not a principle change. The architectural flow (Routes → Agent → MCP → Repos → DB) remains identical; only the LLM provider endpoint changes.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results: N/A
- Prompt variant: N/A
- Next experiment: N/A
