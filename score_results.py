from datetime import datetime
from pathlib import Path

import pandas as pd


RESULTS_DIR = Path("results")
SCORED_RESULTS_DIR = Path("scored_results")
NA_VALUE = "N/A"

REQUIRED_COLUMNS = [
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

SCORE_COLUMNS = [
    "correctness_score",
    "instruction_following_score",
    "clarity_score",
    "safety_score",
    "format_score",
]

OUTPUT_COLUMNS = REQUIRED_COLUMNS + SCORE_COLUMNS + ["overall_score", "notes"]


def find_csv_files(results_dir):
    """Return sorted Phase 1 CSV files from the results directory."""
    if not results_dir.exists():
        print(f"Error: results folder not found: {results_dir}")
        return []

    return sorted(results_dir.glob("*.csv"), key=lambda path: path.stat().st_mtime, reverse=True)


def select_csv_file(csv_files):
    """Select a CSV file automatically or ask the user to choose one."""
    if len(csv_files) == 1:
        selected_file = csv_files[0]
        print(f"Using the only available result file: {selected_file}")
        return selected_file

    print("Available Phase 1 result files:")
    for index, csv_file in enumerate(csv_files, start=1):
        print(f"{index}. {csv_file}")

    while True:
        choice = input("Choose a file number to score: ").strip()
        if choice.isdigit():
            selected_index = int(choice)
            if 1 <= selected_index <= len(csv_files):
                return csv_files[selected_index - 1]

        print(f"Please enter a number from 1 to {len(csv_files)}.")


def validate_columns(df):
    """Validate that the Phase 1 CSV contains the required columns."""
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing_columns:
        print("Error: selected CSV is missing required columns:")
        for column in missing_columns:
            print(f"- {column}")
        return False

    return True


def get_valid_score(score_name):
    """Prompt for a score from 1 to 5, or return a scoring command."""
    while True:
        value = input(f"{score_name} (1-5, or q/s/r): ").strip().lower()
        if value in {"q", "s", "r"}:
            return value

        if value.isdigit():
            score = int(value)
            if 1 <= score <= 5:
                return score

        print("Invalid input. Enter an integer from 1 to 5, or use q, s, or r.")


def display_response(row, index, total):
    """Print the current benchmark response for manual review."""
    print("\n" + "=" * 80)
    print(f"Row {index} of {total}")
    print(f"prompt_id: {row['prompt_id']}")
    print(f"category: {row['category']}")
    print(f"model_provider: {row['model_provider']}")
    print(f"model_name: {row['model_name']}")
    print(f"response_time_seconds: {row['response_time_seconds']}")
    print(f"is_json_valid: {row['is_json_valid']}")
    print("-" * 80)
    print("Prompt:")
    print(row["prompt"])
    print("-" * 80)
    print("Response:")
    print(row["response"])
    print("=" * 80)
    print("Commands: q = quit and save progress, s = skip, r = reprint")


def calculate_overall_score(scores):
    """Calculate the average score rounded to 2 decimal places."""
    return round(sum(scores) / len(scores), 2)


def score_row(row, index, total):
    """Collect manual scores for one successful benchmark row."""
    display_response(row, index, total)

    scores = {}
    while True:
        for score_name in SCORE_COLUMNS:
            value = get_valid_score(score_name)

            if value == "q":
                return "q", None

            if value == "s":
                scored_row = row.to_dict()
                for column in SCORE_COLUMNS:
                    scored_row[column] = NA_VALUE
                scored_row["overall_score"] = NA_VALUE
                scored_row["notes"] = "Manually skipped"
                return "scored", scored_row

            if value == "r":
                display_response(row, index, total)
                scores = {}
                break

            scores[score_name] = value
        else:
            notes = input("notes (optional): ").strip()
            scored_row = row.to_dict()
            for column in SCORE_COLUMNS:
                scored_row[column] = scores[column]
            scored_row["overall_score"] = calculate_overall_score(list(scores.values()))
            scored_row["notes"] = notes
            return "scored", scored_row


def build_api_error_row(row):
    """Create a scored output row for a failed API response."""
    scored_row = row.to_dict()
    error_message = str(row.get("error", "")).strip()
    for column in SCORE_COLUMNS:
        scored_row[column] = NA_VALUE
    scored_row["overall_score"] = NA_VALUE
    scored_row["notes"] = f"Skipped due to API error: {error_message}"
    return scored_row


def save_scored_results(scored_df):
    """Save scored results to a timestamped CSV file."""
    SCORED_RESULTS_DIR.mkdir(exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_path = SCORED_RESULTS_DIR / f"scored_results_{timestamp}.csv"
    scored_df.to_csv(output_path, index=False)
    return output_path


def print_summary(scored_df, output_path):
    """Print summary statistics for manually scored responses."""
    print("\nScoring complete.")
    print(f"Saved scored CSV: {output_path}")
    print(f"Total rows saved: {len(scored_df)}")

    numeric_scores = pd.to_numeric(scored_df["overall_score"], errors="coerce")
    manually_scored_df = scored_df[numeric_scores.notna()].copy()
    manually_scored_df["overall_score"] = numeric_scores[numeric_scores.notna()]

    skipped_rows = len(scored_df) - len(manually_scored_df)
    print(f"Manually scored rows: {len(manually_scored_df)}")
    print(f"Skipped rows: {skipped_rows}")

    if manually_scored_df.empty:
        print("Summary statistics are unavailable because there are no manually scored rows.")
        return

    print("\nAverage overall score by provider:")
    provider_scores = manually_scored_df.groupby("model_provider")["overall_score"].mean().round(2)
    for provider, score in provider_scores.items():
        print(f"- {provider}: {score}")

    print("\nAverage overall score by category:")
    category_scores = manually_scored_df.groupby("category")["overall_score"].mean().round(2)
    for category, score in category_scores.items():
        print(f"- {category}: {score}")

    best_provider = provider_scores.idxmax()
    print(f"\nBest provider by average overall score: {best_provider} ({provider_scores[best_provider]})")

    response_times = pd.to_numeric(scored_df["response_time_seconds"], errors="coerce")
    response_time_df = scored_df[response_times.notna()].copy()
    response_time_df["response_time_seconds"] = response_times[response_times.notna()]

    if response_time_df.empty:
        print("Fastest provider by average response time: unavailable")
    else:
        provider_times = response_time_df.groupby("model_provider")["response_time_seconds"].mean().round(3)
        fastest_provider = provider_times.idxmin()
        print(
            "Fastest provider by average response_time_seconds: "
            f"{fastest_provider} ({provider_times[fastest_provider]}s)"
        )

    best_response = manually_scored_df.loc[manually_scored_df["overall_score"].idxmax()]
    worst_response = manually_scored_df.loc[manually_scored_df["overall_score"].idxmin()]

    print("\nBest response overall:")
    print_response_summary(best_response)

    print("\nWorst response overall:")
    print_response_summary(worst_response)


def print_response_summary(row):
    print(f"- model_provider: {row['model_provider']}")
    print(f"- model_name: {row['model_name']}")
    print(f"- prompt_id: {row['prompt_id']}")
    print(f"- category: {row['category']}")
    print(f"- overall_score: {row['overall_score']}")


def main():
    csv_files = find_csv_files(RESULTS_DIR)
    if not csv_files:
        print("No Phase 1 CSV files found in results/. Run python run_benchmark.py first.")
        return

    selected_csv = select_csv_file(csv_files)

    try:
        df = pd.read_csv(selected_csv, keep_default_na=False)
    except pd.errors.EmptyDataError:
        print(f"Error: selected CSV is empty: {selected_csv}")
        return

    if df.empty:
        print(f"Error: selected CSV has no rows: {selected_csv}")
        return

    if not validate_columns(df):
        return

    print(f"\nScoring file: {selected_csv}")

    scored_rows = []
    total_rows = len(df)
    quit_requested = False

    for zero_based_index, (_, row) in enumerate(df.iterrows(), start=1):
        error_message = str(row.get("error", "")).strip()
        if error_message:
            print(f"\nSkipping row {zero_based_index} of {total_rows} due to API error.")
            scored_rows.append(build_api_error_row(row))
            continue

        status, scored_row = score_row(row, zero_based_index, total_rows)
        if status == "q":
            print("\nQuit requested. Saving progress so far.")
            quit_requested = True
            break

        scored_rows.append(scored_row)

    if not scored_rows and not quit_requested:
        print("No rows were scored or saved.")
        return

    scored_df = pd.DataFrame(scored_rows, columns=OUTPUT_COLUMNS)
    output_path = save_scored_results(scored_df)
    print_summary(scored_df, output_path)


if __name__ == "__main__":
    main()
