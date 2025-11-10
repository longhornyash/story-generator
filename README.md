# Bedtime Story Generator Pipeline

The Bedtime Story Generator is a multi-agent orchestration system that transforms simple prompts or highly detailed briefs into coherent, age-appropriate bedtime stories for children ages 5–10. The pipeline combines explicit planning with iterative quality control so that critical user details—like specific characters, tones, or morals—are respected all the way through to the final draft.

## Why Hybrid Generation?

Large language models often skip or distort user-specified details once they begin drafting. This project avoids that failure mode by splitting generation across specialized agents.

The result is consistent narratives that are both imaginative and faithful to the original request.

## Pipeline Flow: Six-Agent Architecture

1. **Analyzer & Gatekeeper**  
   Classifies the user input (`INVALID`, `MINIMAL`, or `DETAILED`) and extracts explicit constraints—age, tone, setting, required elements, and more. Unsafe or non-story inputs are rejected early.

2. **Metadata Filler**  
   Uses curated defaults (themes, settings, heroes, companions, tones, length bands) to complete any missing fields without overriding user-specified details.

3. **Arc Designer**  
   Produces a structured arc (`beats`, `style`, `narration`) that the writer must follow, locking in pacing, conflict, and tone before drafting begins.

4. **Story Writer**  
   Generates the initial story draft using the metadata, the arc plan, and category-specific strategies (e.g., calm imagery for `bedtime-calm`, sparkly visuals for `magic`).

5. **Judge**  
   Scores the story on narrative structure, emotional impact, readability, and compliance checks (safe content, age appropriateness, metadata alignment). Also captures objective signals like Flesch–Kincaid grade and type-token ratio via `textstat`.

6. **Refiner**  
   If quality thresholds are not met, the refiner revises the draft using the judge’s instructions while preserving key metadata. The loop repeats for up to `MAX_ITERS` or until the story passes all checks.

After a successful run, the CLI optionally accepts user feedback and re-applies the refiner to incorporate the requested changes, followed by another judge pass.

![Pipeline diagram](./pipeline.png)

## Project Layout

- `app.py` — CLI interface for collecting user prompts, running the pipeline, and handling optional feedback loops.
- `pipeline.py` — Core orchestration logic covering all six agents plus the refinement loop.
- `prompts.py` — Prompt templates for every agent, parameterized by metadata and arc details.
- `llm.py` — Thin wrapper around the OpenAI Python SDK (new-style `openai` client).
- `defaults.py` —  Default lists for themes, tones, categories, etc.
- `story_types.py` — Typed dictionaries describing the structured data shared between agents.
- `utils.py` — Helper utilities such as robust JSON parsing and a cross-platform `yes_no` prompt.
- `requirements.txt` — Python dependencies.

## Getting Started

### Prerequisites

- Python 3.9+ (tested on macOS)
- An OpenAI API key with access to `gpt-3.5-turbo` (or compatible) models

### Installation

```bash
pip install -r story-generator/requirements.txt
```

Export your API key before running the app:

```bash
export OPENAI_API_KEY=""
```

### Running the CLI

```bash
python story-generator/app.py
```


## Configuration Highlights

- `QUALITY_THRESHOLD` (`defaults.py`) — Minimum overall score the judge must approve (default `8.5`).
- `MAX_ITERS` (`defaults.py`) — Maximum refinement passes (default `3`).
- `MODEL_NAME` (`llm.py`) — Target OpenAI chat model (`gpt-3.5-turbo` by default); change here to upgrade.