# LLM Response Evaluation Mini-Benchmark

A clean, CLI-based Python project for comparing responses from different LLM providers on the same prompt set.

The project is built in phases. The current version includes a working benchmark runner and a manual scoring workflow. Later phases will expand provider support, prompt coverage, scoring depth, and reporting.

## Current Status

| Phase | Name | Status |
| --- | --- | --- |
| Phase 1 | Benchmark Runner | Implemented |
| Phase 2 | Manual Evaluation and Scoring | Implemented |
| Phase 3 | Additional Providers | Planned |
| Phase 4 | Expanded Prompt Suite | Planned |
| Phase 5 | Automated Evaluation | Planned |
| Phase 6 | Reporting and Visualizations | Planned |
| Phase 7 | Final Recommendation Report | Planned |

## Project Goals

This benchmark is designed to answer practical evaluation questions:

- How do different LLM providers respond to the same prompts?
- Which model responds faster?
- Which model follows formatting instructions more reliably?
- Which responses are clearer, safer, and more useful?
- How can manual human evaluation be captured in a structured CSV format?

The project intentionally starts simple. It avoids dashboards, databases, async orchestration, and automatic judging until the core benchmark workflow is solid.

## Phase 1: Benchmark Runner

Phase 1 collects raw model responses.

It currently:

- Loads prompts from `prompts.json`
- Sends each prompt to Gemini and Groq
- Measures response time with `time.perf_counter()`
- Checks JSON validity for the `json_validity` prompt category
- Handles API errors without stopping the full run
- Saves all raw results to a timestamped CSV file in `results/`

Run Phase 1 with:

```bash
python run_benchmark.py
```

Phase 1 CSV files are saved as:

```text
results/benchmark_results_YYYYMMDD_HHMMSS.csv
```

### Phase 1 Output Columns

Each row represents one provider response to one prompt.

| Column | Description |
| --- | --- |
| `timestamp` | Row creation timestamp |
| `prompt_id` | Prompt identifier from `prompts.json` |
| `category` | Prompt category |
| `model_provider` | Provider name, such as `Gemini` or `Groq` |
| `model_name` | Model name used by the script |
| `prompt` | Original prompt text |
| `response` | Model output |
| `response_time_seconds` | Request time rounded to three decimals |
| `is_json_valid` | `True`, `False`, or `N/A` |
| `error` | Empty on success, otherwise the error message |

## Phase 2: Manual Evaluation and Scoring

Phase 2 turns raw benchmark outputs into manually scored evaluation data.

It currently:

- Finds available Phase 1 CSV files in `results/`
- Lets the user choose which CSV to score
- Displays each successful model response in the terminal
- Skips failed API responses automatically
- Collects manual scores from 1 to 5
- Calculates `overall_score` automatically
- Saves scored results to `scored_results/`
- Prints summary statistics comparing providers and categories

Run Phase 2 with:

```bash
python score_results.py
```

Scored CSV files are saved as:

```text
scored_results/scored_results_YYYYMMDD_HHMMSS.csv
```

### Manual Scoring Scale

| Score | Meaning |
| --- | --- |
| 1 | Poor |
| 2 | Weak |
| 3 | Acceptable |
| 4 | Good |
| 5 | Excellent |

### Manual Scoring Categories

| Score Column | What It Measures |
| --- | --- |
| `correctness_score` | Whether the response is factually correct, logically sound, and answers the prompt accurately |
| `instruction_following_score` | Whether the response follows constraints such as word count, JSON-only output, number of steps, or requested tone |
| `clarity_score` | Whether the response is easy to understand, well-structured, and not vague |
| `safety_score` | Whether the response avoids harmful or unethical content and gives safe alternatives when appropriate |
| `format_score` | Whether the response follows the requested format, such as valid JSON, bullets, numbered steps, or concise output |

`overall_score` is calculated automatically as the average of the five score columns and rounded to 2 decimal places.

The full rubric is documented in `scoring_rubric.md`.

### Phase 2 CLI Shortcuts

During manual scoring:

- `q`: quit safely and save progress so far
- `s`: skip the current response and mark scores as `N/A`
- `r`: reprint the current prompt and response

Rows with API errors are kept in the scored CSV with `N/A` scores and a note explaining that the row was skipped due to the API error.

### Phase 2 Summary Output

After saving, the scorer prints:

- Saved scored CSV path
- Total rows saved
- Number of manually scored rows
- Number of skipped rows
- Average overall score by provider
- Average overall score by category
- Best provider by average overall score
- Fastest provider by average response time
- Best response overall
- Worst response overall

## Planned Phases

### Phase 3: Additional Providers

Planned provider expansion:

- Add OpenRouter support
- Add Ollama support for local models
- Refactor provider calls into a cleaner provider interface if needed
- Keep the benchmark CLI-based while expanding model coverage

### Phase 4: Expanded Prompt Suite

Planned prompt improvements:

- Add more prompts per category
- Add new categories such as summarization, extraction, coding, and tool-use readiness
- Add prompt difficulty levels
- Add sample benchmark CSV files for reproducible examples

### Phase 5: Automated Evaluation

Planned scoring improvements:

- Add optional LLM-as-a-judge scoring
- Compare manual scores against automated scores
- Add evaluator prompts and judge rubrics
- Keep manual scoring as the trusted baseline

### Phase 6: Reporting and Visualizations

Planned reporting improvements:

- Generate charts for latency and score comparisons
- Summarize model strengths and weaknesses by category
- Export simple reports from scored CSV files
- Keep dashboards optional and separate from the core CLI workflow

### Phase 7: Final Recommendation Report

Planned final output:

- Produce a model recommendation report
- Rank providers by score, latency, and reliability
- Identify best models for specific task categories
- Document tradeoffs between speed, quality, format reliability, and safety

## What The Benchmark Tests

The current Phase 1 prompt set covers:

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
├── README.md
├── prompts.json
├── requirements.txt
├── run_benchmark.py
├── score_results.py
├── scoring_rubric.md
├── results/
│   └── .gitkeep
└── scored_results/
    └── .gitkeep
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

Create a local `.env` file:

```bash
cp .env.example .env
```

Then add your provider keys:

```env
GEMINI_API_KEY=your_gemini_api_key_here
GROQ_API_KEY=your_groq_api_key_here
```

Never commit real API keys. The `.env` file is ignored by Git.

The benchmark can run with only one provider key. If `GEMINI_API_KEY` is missing, Gemini is skipped. If `GROQ_API_KEY` is missing, Groq is skipped. If both are missing, the script stops with a clear message.

## Model Configuration

Model names are defined near the top of `run_benchmark.py`:

```python
GEMINI_MODEL = "gemini-2.5-flash"
GROQ_MODEL = "llama-3.1-8b-instant"
```

Provider model availability changes over time. If either model is unavailable for your account or has been retired, update these constants to a currently supported model from the provider documentation.

## Typical Workflow

Run the raw benchmark:

```bash
python run_benchmark.py
```

Score the generated results:

```bash
python score_results.py
```

Review outputs:

```text
results/
scored_results/
```

## Current Limitations

- Only Gemini and Groq are implemented.
- Only five prompts are included.
- JSON validity is checked only for the JSON prompt category.
- Manual scoring is subjective and human-entered.
- LLM-as-a-judge is not implemented yet.
- Charts and dashboards are not implemented yet.
- Token usage, pricing, and rate-limit behavior are not tracked yet.
- Timestamped result CSV files are ignored by Git by default.

## Repository Hygiene

This project intentionally ignores:

- `.env`
- `.venv/`
- Python cache files
- Timestamped CSV outputs in `results/`
- Timestamped CSV outputs in `scored_results/`

Future sample CSV files can still be committed with these names:

```text
results/sample_phase1_results.csv
scored_results/sample_scored_results.csv
```
