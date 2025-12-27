# The Prometheus Protocol

A **multi-generational AI learning system** where AI agents learn, die, and pass knowledge to their successors - mimicking how human civilizations accumulate wisdom across generations.

## The Core Concept

### The Problem We're Solving
Traditional AI agents start fresh every session. They don't learn from past failures. They can't accumulate wisdom. Each instance is isolated - no collective memory, no institutional knowledge.

### Our Solution: Generational Learning

```
Generation 1: AI experiments → Dies → Leaves knowledge
                                          ↓
Generation 2: Inherits knowledge → Experiments → Dies → Leaves MORE knowledge
                                                              ↓
Generation 3: Inherits ALL knowledge → Experiments smarter → ...
```

## Architecture

### Phase 1: The Alchemy Lab
A deterministic text-based environment where AI agents experiment:
- **5 ingredients** (A, B, C, D, E)
- **Hidden recipes** to discover (some reward, some kill)
- **The Philosopher's Stone** - ultimate goal requiring multi-step discovery
- Death is permanent, but knowledge survives

### Phase 2: The Multi-Agent System

#### The Practitioner
- Uses **ReAct** (Reason + Act) loop: Observe → Think → Plan → Decide → Act → Reflect
- Experiments in the lab, documents reasoning
- Dies and generates a "life log" of their experience

#### The Council of Elders
Six AI agents who debate what knowledge to preserve:

| Elder | Role | Activates |
|-------|------|-----------|
| **Scientist** | Analyzes patterns, proposes hypotheses | Always |
| **Safety Officer** | Warns of dangers, prevents deaths | Always |
| **Archivist** | Writes the Manual, ensures clarity | Always |
| **Statistician** | Tracks metrics, identifies trends | Gen 3+ |
| **Historian** | Compares to past generations | Gen 5+ |
| **Philosopher** | Resolves conflicts, ethical guidance | On conflict |

#### The Debate Structure
```
Opening Statements → Cross-Examination → Closing Arguments → Deliberation → Synthesis
```
Each Elder argues their perspective. The Archivist synthesizes into the new Manual.

### The Knowledge System (3 Tiers)

1. **Core Manual** (500 words max) - Human-readable wisdom, passed to each Practitioner
2. **Knowledge Base** (JSON) - Structured data: recipes, dangers, hypotheses
3. **Generational Memory** - Full logs of every generation for deep analysis

### Intelligence Features

- **Pattern Detection** - Finds recurring successes/failures across generations
- **Superstition Detection** - Identifies false beliefs that got "stuck" in the Manual
- **Confidence Scoring** - Tracks how reliable each piece of knowledge is

## Why This Is Extraordinary

### 1. Solves the "Goldfish Memory" Problem
Most AI agents forget everything between sessions. Prometheus creates persistent, evolving knowledge that improves over time.

### 2. Multi-Agent Deliberation
Instead of one AI making decisions, a council of specialized agents debate - catching blind spots, challenging assumptions, balancing risk vs. reward.

### 3. Self-Correcting Knowledge
The superstition detector identifies when false beliefs get encoded. The system can unlearn bad information - something most AI systems cannot do.

### 4. Emergent Institutional Knowledge
Like human organizations develop culture and best practices over decades, Prometheus develops "institutional wisdom" across generations.

### 5. Death as a Feature
Death isn't failure - it's data. Each death teaches the next generation what NOT to do. The system learns from mortality.

### 6. Scalable to Real Problems
While we use an Alchemy Lab for testing, this architecture could apply to:
- Autonomous research systems
- Self-improving code agents
- Long-running scientific discovery
- Game-playing AI that gets smarter over time

## The Vision

Imagine an AI system that:
- Runs for **months or years**
- Gets **smarter with each generation**
- **Remembers everything** important
- **Debates itself** to avoid mistakes
- **Corrects its own false beliefs**
- Builds **institutional knowledge** like a civilization

That's Prometheus.

## Project Structure

```
The Prometheus Protocol/
├── alchemy_lab/           # Phase 1: The environment
│   ├── environment.py     # Main AlchemyLab class
│   ├── recipes.py         # Hidden recipe system
│   └── observations.py    # LLM-readable state formatting
│
├── prometheus/            # Phase 2: The multi-agent system
│   ├── agents/            # Agent framework
│   │   ├── base.py        # BaseAgent class
│   │   ├── practitioner.py # The experimenter
│   │   ├── elders/        # Council members
│   │   └── behaviors/     # ReAct, Reflection
│   │
│   ├── knowledge/         # Knowledge management
│   │   ├── manual.py      # Core Manual (500 words)
│   │   ├── knowledge_base.py # Structured JSON KB
│   │   ├── memory.py      # Generational memory
│   │   └── schemas.py     # Data structures
│   │
│   ├── council/           # Council of Elders
│   │   ├── session.py     # Debate orchestration
│   │   └── debate.py      # Debate mechanics
│   │
│   ├── analysis/          # Intelligence features
│   │   ├── patterns.py    # Pattern detection
│   │   ├── superstitions.py # False belief detection
│   │   └── metrics.py     # Performance tracking
│   │
│   ├── llm/               # LLM abstraction
│   │   ├── provider.py    # Base interface
│   │   ├── anthropic.py   # Claude support
│   │   ├── openai.py      # GPT support
│   │   ├── gemini.py      # Gemini support
│   │   └── factory.py     # Provider creation
│   │
│   ├── config.py          # Configuration system
│   ├── orchestrator.py    # Main orchestrator
│   └── generation.py      # Generation runner
│
├── tests/                 # 184 tests
│   ├── alchemy_lab/       # Environment tests (76)
│   └── prometheus/        # System tests (108)
│
├── run.py                 # Main entry point
└── .env                   # API keys
```

## Current Status

| Component | Status | Tests |
|-----------|--------|-------|
| Alchemy Lab Environment | ✅ Complete | 76 |
| Knowledge System | ✅ Complete | ✅ |
| Agent Framework | ✅ Complete | ✅ |
| Council of Elders | ✅ Complete | ✅ |
| Pattern/Superstition Detection | ✅ Complete | ✅ |
| Orchestrator | ✅ Complete | ✅ |
| Integration Tests | ✅ Complete | 108 |
| **Total Tests Passing** | **184** | ✅ |

## Quick Start

1. **Install dependencies:**
   ```bash
   pip install python-dotenv anthropic openai google-generativeai
   ```

2. **Set up API key in `.env`:**
   ```
   GOOGLE_API_KEY=your_gemini_api_key_here
   ```

3. **Run the protocol:**
   ```bash
   python run.py
   ```

## Configuration

Edit `run.py` to customize:
- Number of generations
- Steps per generation
- LLM provider (Gemini, OpenAI, Anthropic)
- Council verbosity

## Running Tests

```bash
python -m pytest tests/ -v
```

---

*"We are not building an AI that learns. We are building an AI civilization that evolves."*
