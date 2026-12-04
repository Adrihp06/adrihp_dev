---
title: "Travel Ruter — my own AI travel-planning product"
category: projects
summary: "Travel Ruter is a trip-planning product I design and build myself, started in September 2025: interactive maps, itineraries, routes, budgets, shared trips and community guides, with an AI assistant that reads and edits each user's real trip through typed MCP tools, and a remote MCP server so that ChatGPT and Claude can work on trips too."
role: "Designer and developer (product, frontend, backend, AI agents)"
start: "2025-09"
tags: ["ai-agents", "mcp", "pydantic-ai", "fastapi", "postgis", "react", "evaluation", "product"]
links:
  - { label: "Travel Ruter", url: "https://travelruter.com" }
  - { label: "Technical study: Making a travel agent do less work", url: "https://adrihp.dev/blog/jev-travel-ruter-context-cache-agent-efficiency/" }
order: 1
draft: false
updated: "2026-12-03"
---

Travel Ruter is the project I most want to show in AI. It is my own product: I design it and build the frontend, the backend and the AI agents. I started it in September 2025 and I keep working on it. It is live at travelruter.com, in English and Spanish, with around 100 early users.

## What it is

Travel Ruter brings a whole trip into one workspace:

- **Planning.** Destinations, places, accommodations, daily itineraries, routes by road and public transport, budgets, notes, documents and photos, all on interactive maps.
- **Guided trip creation.** A new trip can start from a step-by-step form or from a conversation with the assistant, and the result is a draft the user reviews.
- **Sharing.** Trips are shared with other people with roles (owner, editor, viewer). The trip is shared; each person's chat with the assistant is their own.
- **Community guides.** Users can publish a trip as a free guide, and others import it as their own private, editable copy.
- **Saving from the web.** A browser extension saves TikTok and Instagram videos, web pages and Google Maps places into a list or a trip.

## The AI assistant

The assistant works on the user's real, saved trip instead of answering only from its context. It searches for places, plans and reorders days, calculates routes, tracks the budget and edits the trip.

- **Typed tools.** It acts through typed MCP tools, never by writing to the database directly.
- **The user decides.** Places the assistant suggests stay as tentative suggestions until the user accepts them, and changes to the trip need the user's approval, checked on the server. The assistant cannot book or pay for anything.
- **Trip memory.** Each trip keeps the travellers' preferences (diet, interests, pace), and the assistant uses them in its answers. What it learns from a conversation becomes a suggestion the user reviews, never a silent change.
- **Models.** It runs on Anthropic, OpenAI and Gemini models. Small decision models answer closed questions, such as whether a conversation brought something worth remembering, whether two places are the same, or whether a photo is valid.
- **Working with ChatGPT and Claude.** A remote MCP server lets external AI clients read and edit a user's trips. Travel Ruter is its own OAuth 2.1 authorization server, and writes from those clients can require the user's confirmation.

## How I keep it reliable

- **Evaluation before every change.** A frozen set of 50 scenarios, graded with a rubric by an LLM judge plus checks on what was actually saved, gates every change to the agent. Its regressions have made me revert changes, for example a change to web search.
- **Tracing.** Every conversation is traced with Logfire/OpenTelemetry (model, tool calls, tokens, cost, latency), and each turn records the agent version that answered it. Conversations are stored anonymized.
- **Published study.** I published a same-model comparison of the previous agent architecture against a new one ("Making a travel agent do less work", linked above): mean latency fell 45% (12.2 s to 6.7 s), inference cost fell 42%, and the share of cached input rose from 77% to 83%, with the same rate of correctly saved changes. It is a small, controlled offline evaluation, not an A/B test with users, and the study states its limits. The architecture has been simplified since the study.

## My role

I am the only person who designs and builds the product:

- **Product and design**: the interface, the information architecture of a trip and the behaviour of the assistant.
- **Frontend**: React and TypeScript, with Mapbox maps.
- **Backend**: Python and FastAPI, async SQLAlchemy, PostgreSQL with PostGIS.
- **AI**: the PydanticAI assistant, its tools, the MCP servers, evaluation and tracing.
- **Operations**: the containerized stack, automated checks and releases, monitoring.

## Status and limits

- It is a product I build and run myself, at an early stage. I do not state revenue.
- The code is private. The public references are travelruter.com and the technical study.
