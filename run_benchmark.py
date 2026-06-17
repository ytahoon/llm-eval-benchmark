import json
import os
import time
from datetime import datetime
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from google import genai
from groq import Groq
from tqdm import tqdm


GEMINI_MODEL = "gemini-2.5-flash"
GROQ_MODEL = "llama-3.1-8b-instant"

PROMPTS_FILE = Path("prompts.json")
RESULTS_DIR = Path("results")
JSON_VALIDITY_CATEGORY = "json_validity"
PLACEHOLDER_API_KEYS = {
    "GEMINI_API_KEY": "your_gemini_api_key_here",
    "GROQ_API_KEY": "your_groq_api_key_here",
}
CSV_COLUMNS = [
    "timestamp",
    "prompt_id",
    "category",
    "model_provider",
    "model_name",
    "prompt",
    "response",
    "response_time_seconds",
    "is_json_valid",
    "error",
]


def load_prompts(file_path):
    """Load benchmark prompts from a JSON file."""
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


def is_valid_json(text):
    """Return True when text can be parsed as JSON, otherwise False."""
    try:
        json.loads(text)
        return True
    except json.JSONDecodeError:
        return False


def call_gemini(prompt):
    """Send a prompt to Gemini and return the response text."""
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
    )
    return response.text or ""


def call_groq(prompt):
    """Send a prompt to Groq and return the response text."""
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content or ""


def build_result_row(prompt_data, provider, model_name, response, response_time, error):
    is_json_result = "N/A"
    if prompt_data["category"] == JSON_VALIDITY_CATEGORY:
        is_json_result = is_valid_json(response) if not error else False

    return {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "prompt_id": prompt_data["id"],
        "category": prompt_data["category"],
        "model_provider": provider,
        "model_name": model_name,
        "prompt": prompt_data["prompt"],
        "response": response,
        "response_time_seconds": round(response_time, 3),
        "is_json_valid": is_json_result,
        "error": error,
    }


def run_provider_prompt(prompt_data, provider, model_name, call_function):
    start_time = time.perf_counter()
    response = ""
    error = ""

    try:
        response = call_function(prompt_data["prompt"])
    except Exception as exc:
        error = str(exc)

    response_time = time.perf_counter() - start_time
    return build_result_row(
        prompt_data=prompt_data,
        provider=provider,
        model_name=model_name,
        response=response,
        response_time=response_time,
        error=error,
    )


def save_results(results):
    """Save benchmark results to a timestamped CSV file."""
    RESULTS_DIR.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = RESULTS_DIR / f"benchmark_results_{timestamp}.csv"

    dataframe = pd.DataFrame(results, columns=CSV_COLUMNS)
    dataframe.to_csv(output_path, index=False)
    return output_path


def has_real_api_key(env_var_name):
    value = os.getenv(env_var_name, "").strip()
    return bool(value) and value != PLACEHOLDER_API_KEYS.get(env_var_name)


def get_available_providers():
    providers = []

    if has_real_api_key("GEMINI_API_KEY"):
        providers.append(("Gemini", GEMINI_MODEL, call_gemini))
    else:
        print("Warning: GEMINI_API_KEY is missing or still a placeholder. Skipping Gemini.")

    if has_real_api_key("GROQ_API_KEY"):
        providers.append(("Groq", GROQ_MODEL, call_groq))
    else:
        print("Warning: GROQ_API_KEY is missing or still a placeholder. Skipping Groq.")

    return providers


def run_benchmark():
    load_dotenv()

    prompts = load_prompts(PROMPTS_FILE)
    providers = get_available_providers()

    if not providers:
        print("No API keys found. Add at least one key to .env before running:")
        print("  GEMINI_API_KEY=your_gemini_api_key_here")
        print("  GROQ_API_KEY=your_groq_api_key_here")
        return

    print("Starting LLM Response Evaluation Mini-Benchmark")
    print(f"Loaded {len(prompts)} prompts.")
    print("Enabled providers: " + ", ".join(provider[0] for provider in providers))

    results = []
    total_runs = len(prompts) * len(providers)

    with tqdm(total=total_runs, desc="Running benchmark", unit="request") as progress:
        for prompt_data in prompts:
            for provider, model_name, call_function in providers:
                progress.set_postfix(
                    provider=provider,
                    prompt_id=prompt_data["id"],
                )
                result = run_provider_prompt(
                    prompt_data=prompt_data,
                    provider=provider,
                    model_name=model_name,
                    call_function=call_function,
                )
                results.append(result)
                progress.update(1)

    output_path = save_results(results)
    print(f"Benchmark complete. Results saved to {output_path}")


if __name__ == "__main__":
    run_benchmark()
