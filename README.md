# SEN312 Lab 1: Smart Study Room Agent

**Course:** SEN312 — AI and Expert Systems
**Institution:** Veritas University, Abuja — Department of Software Engineering
**Lab:** Building an Agentic AI

---

## Overview

This project implements an autonomous **Smart Study Room Agent** — a program that continuously monitors a simulated study room and takes corrective actions to keep a student focused. It is built around the **Perception → Reason → Act** loop that sits at the heart of all agentic AI systems.

The agent perceives three room variables (temperature, light level, noise level) and selects actions such as `COOL_ROOM`, `MUTE_NOISE`, or `INCREASE_LIGHT` to push conditions toward an ideal range. Performance is measured by a **focus score** (0.0 – 1.0); the goal is to exceed **0.75**.

Two interchangeable reasoning engines are implemented and compared head-to-head:

- **Rule-Based Agent** — an expert system using hand-crafted IF-THEN production rules evaluated in priority order (forward chaining, first-match conflict resolution). No API key needed.
- **LLM-Driven Agent** — the same agent loop but `reason()` is replaced by a GPT API call. The model receives the room state as a natural language prompt and returns the chosen action.

An **extension task** adds a `PLAY_FOCUS_MUSIC` action that fires only when all physical conditions are already optimal but the focus score is still below target, providing a small +0.05 bonus.

---

## Project Structure

```
├── environment.py       # Simulated room; state, actions, focus score computation
├── agent_core.py        # Abstract base agent with the PA loop
├── rule_based_agent.py  # Concrete agent using IF-THEN rules
├── llm_agent.py         # Concrete agent using OpenAI GPT
├── evaluate_agents.py   # Runs both agents on identical seeds & prints comparison
├── requirements.txt
├── .env.example         # Template — copy to .env and add your API key
├── tasks.md             # Project taskboard
└── CLAUDE.md            # Guidance for Claude Code
```

---

## Setup

### 1. Create and activate a virtual environment

```powershell
# Create the venv (uses uv — fast Rust-based package manager)
uv venv

# Activate it
.venv\Scripts\activate
```

### 2. Install dependencies

```powershell
uv pip install -r requirements.txt
```

### 3. Configure your API key

```powershell
# Copy the example file
copy .env.example .env

# Open .env and replace the placeholder with your real key:
# OPENAI_API_KEY=sk-your-actual-key-here
```

---

## Running

```powershell
# Rule-based agent only (no API key needed)
python rule_based_agent.py

# LLM agent only
python llm_agent.py

# Full evaluation — runs both agents and prints a comparison table
python evaluate_agents.py
```

---

## Architecture

```
StudyRoomEnvironment          ← world state + action effects + focus score
        │
        └── StudyRoomAgent (base)
                │   perceive() → reason() → act() → evaluate()
                │
                ├── RuleBasedAgent   reason() = first-match IF-THEN rules
                └── LLMAgent         reason() = GPT API call
```

**Focus score** is a weighted average of how close each physical variable is to its ideal range:

| Variable    | Ideal Range   |
| ----------- | ------------- |
| Temperature | 20 – 24 °C    |
| Light level | 400 – 600 lux |
| Noise level | ≤ 45 dB       |

**Extension task:** The `PLAY_FOCUS_MUSIC` action provides a +0.05 focus bonus when all physical conditions are already optimal but the score is still below 0.75.

---

## Key Findings

Results from running `evaluate_agents.py` across 5 seeded runs (identical starting conditions for both agents):

### Evaluation Results

| Metric | Rule-Based | LLM-Driven |
| --- | --- | --- |
| Avg Final Focus Score | **0.813** | 0.734 |
| Goal Achievement Rate | **100%** | 80% |
| Avg Steps to Goal | 3.4 | 2.8* |

*\*LLM average excludes Run 2 where the goal was never reached.*

### Per-Run Breakdown

| Run | Rule-Based Score | Steps | LLM Score | Steps |
| --- | --- | --- | --- | --- |
| 1 | 0.750 | 6 | 0.750 | 6 |
| 2 | 0.792 | 7 | 0.399 | 20 (failed) |
| 3 | 0.757 | 2 | 0.757 | 3 |
| 4 | 1.000 | 1 | 1.000 | 1 |
| 5 | 0.766 | 1 | 0.766 | 1 |

### Analysis

**Transparency**
Every rule-based decision is traceable to a named, human-readable condition. When the LLM failed Run 2, it got stuck oscillating between `COOL_ROOM` and `HEAT_ROOM` for all 20 steps — the temperature hovered on the boundary and the model reversed its own decision each step with no memory of prior actions. The rule-based agent cannot oscillate by design: once temperature is inside 20–24°C the condition is simply false and the agent moves on to the next problem.

**Performance**
The rule-based agent achieved the goal in 100% of runs with an average final score of 0.813. The LLM achieved it in 80% of runs with an average of 0.734. The LLM's apparent advantage in average steps (2.8 vs 3.4) is misleading — it excludes the 20 wasted steps in the failed run.

**Adaptability**
The LLM has a structural advantage here: adding a new room variable (e.g. humidity) only requires updating the natural language prompt. The rule-based agent requires manually writing a new lambda condition and deciding its priority relative to existing rules. However, this theoretical flexibility came at a reliability cost in practice.


