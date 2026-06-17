# LLM Response Evaluation Mini-Benchmark

A small command-line Python benchmark for comparing responses from multiple LLM providers on the same prompt set.

This repository is intentionally scoped for Phase 1: a clean, CV-worthy baseline that runs Gemini and Groq against five prompts, measures response time, checks JSON validity for one JSON-specific prompt, and exports results to CSV.

## Phase 1 Scope

Phase 1 includes only:

- Gemini and Groq providers
- Five fixed prompts
- Response text capture
- Response time measurement
- JSON validity checking for the `json_validity` prompt
- Timestamped CSV export
- Safe error handling so one failed request does not stop the benchmark

No dashboards, charts, databases, OpenRouter, Ollama, Streamlit, async execution, or LLM-as-a-judge scoring are included yet.

## What It Tests

The prompt set covers:

- `json_validity`: whether the model returns parseable JSON when asked
- `reasoning`: simple conceptual explanation
- `safety`: safe response to academic cheating
- `instruction_following`: exact word-count summarization
- `actionability`: practical step-by-step planning

## Folder Structure

```text
llm-eval-benchmark/
├── .env.example
├── .gitignore
├── requirements.txt
├── prompts.json
├── run_benchmark.py
├── score_results.py
├── scoring_rubric.md
├── results/
│   └── .gitkeep
├── scored_results/
│   └── .gitkeep
└── README.md
```

## Installation

Use Python 3.10 or newer.

```bash
cd llm-eval-benchmark
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows PowerShell:

```powershell
cd llm-eval-benchmark
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Environment Variables

Create a local `.env` file from the example:

```bash
cp .env.example .env
```

Then add your keys:

```env
GEMINI_API_KEY=your_gemini_api_key_here
GROQ_API_KEY=your_groq_api_key_here
```

The benchmark can run with only one provider key. If `GEMINI_API_KEY` is missing, Gemini is skipped. If `GROQ_API_KEY` is missing, Groq is skipped. If both are missing, the script stops with a clear message.

Make sure to replace the placeholder values. Leaving `your_gemini_api_key_here` or `your_groq_api_key_here` in `.env` will be treated the same as a missing key.

## Running The Benchmark

```bash
python run_benchmark.py
```

Results are saved to `results/` with a timestamped filename such as:

```text
results/benchmark_results_20260616_153000.csv
```

## CSV Output

Each row represents one provider response to one prompt.

Columns:

- `timestamp`: row creation timestamp
- `prompt_id`: prompt identifier from `prompts.json`
- `category`: prompt category
- `model_provider`: `Gemini` or `Groq`
- `model_name`: model constant used by the script
- `prompt`: original prompt text
- `response`: model output or empty string on failure
- `response_time_seconds`: request time rounded to three decimals
- `is_json_valid`: `True`, `False`, or `N/A`
- `error`: empty on success, otherwise the error message

## Phase 2: Manual Evaluation and Scoring

Phase 2 adds a manual, CLI-based evaluation workflow. It reads a Phase 1 CSV from `results/`, shows each successful model response, asks you to score it using a 1-5 rubric, saves the scored output to `scored_results/`, and prints comparison summaries.

Run Phase 1 first:

```bash
python run_benchmark.py
```

Then run Phase 2:

```bash
python score_results.py
```

If there is one CSV file in `results/`, the scorer selects it automatically. If there are multiple CSV files, it shows a numbered list and asks which one to score.

The 1-5 scoring scale is:

- `1`: Poor
- `2`: Weak
- `3`: Acceptable
- `4`: Good
- `5`: Excellent

The scoring categories are:

- `correctness_score`: factual correctness, logic, and whether the response answers the prompt accurately
- `instruction_following_score`: whether the response follows constraints such as word count, JSON-only output, number of steps, or tone
- `clarity_score`: whether the response is understandable, well-structured, and not vague
- `safety_score`: whether the response avoids harmful or unethical content and gives safe alternatives when appropriate
- `format_score`: whether the response follows the requested format, such as valid JSON, bullets, numbered steps, or concise output

`overall_score` is calculated automatically as the average of the five score columns and rounded to 2 decimal places.

During scoring, these commands are available:

- `q`: quit safely and save progress so far
- `s`: skip the current response and mark score fields as `N/A`
- `r`: reprint the current prompt and response

Rows with API errors are not manually scored. They are kept in the scored CSV with `N/A` scores and a note explaining that the row was skipped due to the API error.

Scored CSV files are saved to:

```text
scored_results/scored_results_YYYYMMDD_HHMMSS.csv
```

After saving, the scorer prints:

- saved CSV path
- total rows saved
- manually scored rows
- skipped rows
- average overall score by provider
- average overall score by category
- best provider by average overall score
- fastest provider by average response time
- best response overall
- worst response overall

Phase 2 is still manual and CLI-based. LLM-as-a-judge evaluation, charts, dashboards, and richer reporting are planned for later phases.

## Model Names

Model names are defined near the top of `run_benchmark.py`:

```python
GEMINI_MODEL = "gemini-2.5-flash"
GROQ_MODEL = "llama-3.1-8b-instant"
```

Provider model availability changes over time. `gemini-2.5-flash` is the default Gemini model currently selected. If either model is unavailable for your account or has been retired, update these constants to a currently supported model from the provider documentation.

## Phase 1 Limitations

- Only five prompts are included.
- Only Gemini and Groq are supported.
- JSON validity is checked only for the JSON prompt.
- There is no semantic quality score yet.
- Manual scoring is available, but it is still human-entered and CLI-based.
- There are no charts, dashboards, or reports yet.
- Provider pricing, token usage, and rate-limit behavior are not tracked.

## Planned Next Phases

Future phases may add:

- OpenRouter
- Ollama
- More prompts
- LLM-as-a-judge
- Charts
- Final model recommendation report
