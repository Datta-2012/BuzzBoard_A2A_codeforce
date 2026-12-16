###########################

# import argparse
# import json
# from pathlib import Path
# from concurrent.futures import ThreadPoolExecutor, as_completed

# from app.graph.workflow import zylo_graph
# from app.evaluation.evaluator import evaluate_output


# def load_jsonl(path):
#     rows = []
#     with open(path, "r", encoding="utf-8") as f:
#         for line_number, line in enumerate(f, start=1):
#             if line.strip():
#                 try:
#                     rows.append(json.loads(line))
#                 except json.JSONDecodeError as exc:
#                     raise ValueError(f"Invalid JSON on line {line_number}: {exc}") from exc

#     print(f"Loaded {len(rows)} rows")
#     return rows


# def process_row(row):
#     """
#     Process one dataset row.

#     This function is executed in parallel by ThreadPoolExecutor.
#     """
#     row_id = row.get("id")
#     print(f"[START] Processing example {row_id}")

#     try:
#         brief = row["brief"]

#         # BEFORE: evaluate existing output
#         before_eval = evaluate_output(brief, row["generated_output"], use_llm_judge=True)

#         # AFTER: execute fixed Zylo pipeline
#         result = zylo_graph.invoke({"brief": brief})
#         output = result["final_output"]

#         # AFTER: evaluate fixed output
#         after_eval = evaluate_output(brief, output, use_llm_judge=True)

#         print(f"[DONE] Processing example {row_id}")

#         return {
#             "id": row_id,
#             "status": "success",
#             "human_label": row.get("label"),
#             "human_rewrite_notes": row.get("human_rewrite_notes"),
#             "before_output": row["generated_output"],
#             "before_evaluation": before_eval,
#             "after_output": output,
#             "after_evaluation": after_eval,
#         }

#     except Exception as exc:
#         print(f"[ERROR] Example {row_id}: {type(exc).__name__}: {exc}")
#         return {
#             "id": row_id,
#             "status": "error",
#             "error_type": type(exc).__name__,
#             "error": str(exc),
#             "human_label": row.get("label"),
#             "human_rewrite_notes": row.get("human_rewrite_notes"),
#         }


# def run(dataset_path, report_path, max_workers=4):
#     rows = load_jsonl(dataset_path)
#     results = []

#     print(f"\nStarting evaluation with {max_workers} workers...")

#     # PARALLEL PROCESSING
#     with ThreadPoolExecutor(max_workers=max_workers) as executor:
#         futures = {executor.submit(process_row, row): row.get("id") for row in rows}

#         for future in as_completed(futures):
#             row_id = futures[future]
#             try:
#                 result = future.result()
#                 results.append(result)
#                 print(f"[COLLECTED] Example {row_id}")
#             except Exception as exc:
#                 print(f"[FATAL ERROR] Example {row_id}: {exc}")
#                 results.append({
#                     "id": row_id,
#                     "status": "error",
#                     "error_type": type(exc).__name__,
#                     "error": str(exc),
#                 })

#     # SORT RESULTS BY ID
#     def sort_key(item):
#         try:
#             return int(item["id"])
#         except Exception:
#             return 999999

#     results.sort(key=sort_key)

#     print(f"\nCompleted {len(results)} examples")

#     # ONLY SUCCESSFUL RESULTS
#     successful_results = [r for r in results if r.get("status") == "success"]
#     failed_results = [r for r in results if r.get("status") == "error"]

#     print(f"Successful: {len(successful_results)}")
#     print(f"Failed: {len(failed_results)}")

#     # METRICS
#     metrics = [
#         "structural_validity",
#         "usp_coverage",
#         "audience_coverage",
#         "customer_language_coverage",
#         "llm_judge_score",
#         "overall_score",
#     ]

#     def aggregate_for(key):
#         agg = {}
#         for metric in metrics:
#             values = []
#             for r in successful_results:
#                 evaluation = r.get(key)
#                 if not evaluation:
#                     continue
#                 metric_values = evaluation.get("metrics", {})
#                 value = metric_values.get(metric)
#                 if value is not None:
#                     values.append(value)

#             agg[metric] = round(sum(values) / len(values), 4) if values else None
#         return agg

#     aggregate_before = aggregate_for("before_evaluation")
#     aggregate_after = aggregate_for("after_evaluation")

#     print("\nAggregate BEFORE:")
#     print(json.dumps(aggregate_before, indent=2))

#     print("\nAggregate AFTER:")
#     print(json.dumps(aggregate_after, indent=2))

#     # SHIP COUNTS
#     ship_before = sum(r["before_evaluation"]["decision"] == "SHIP" for r in successful_results)
#     ship_after = sum(r["after_evaluation"]["decision"] == "SHIP" for r in successful_results)

#     no_ship_before = len(successful_results) - ship_before
#     no_ship_after = len(successful_results) - ship_after

#     print(f"\nSHIP before: {ship_before}")
#     print(f"SHIP after: {ship_after}")

#     # HUMAN LABEL AGREEMENT
#     def harness_agrees_with_human(r, key):
#         decision = r[key]["decision"]
#         human = r.get("human_label")
#         return (
#             (decision == "SHIP" and human == "accept")
#             or (decision == "NO_SHIP" and human == "reject")
#         )

#     if successful_results:
#         harness_accuracy_before = sum(
#             harness_agrees_with_human(r, "before_evaluation") for r in successful_results
#         ) / len(successful_results)
#     else:
#         harness_accuracy_before = 0.0

#     # REPORT
#     report = {
#         "dataset": str(dataset_path),
#         "examples": len(results),
#         "successful_examples": len(successful_results),
#         "failed_examples": len(failed_results),
#         "max_workers": max_workers,
#         "aggregate_metrics_before": aggregate_before,
#         "aggregate_metrics_after": aggregate_after,
#         "ship_count_before": ship_before,
#         "ship_count_after": ship_after,
#         "no_ship_count_before": no_ship_before,
#         "no_ship_count_after": no_ship_after,
#         "harness_accuracy_vs_human_label": round(harness_accuracy_before, 4),
#         "failed_rows": failed_results,
#         "results": results,
#     }

#     # SAVE REPORT
#     output_path = Path(report_path)
#     output_path.parent.mkdir(parents=True, exist_ok=True)

#     with open(output_path, "w", encoding="utf-8") as f:
#         json.dump(report, f, indent=2, ensure_ascii=False)

#     print("\n================================")
#     print("Evaluation completed")
#     print("================================")
#     print(f"Examples: {len(results)}")
#     print(f"Successful: {len(successful_results)}")
#     print(f"Failed: {len(failed_results)}")
#     print(f"SHIP before: {ship_before}")
#     print(f"SHIP after: {ship_after}")
#     print(f"Report: {output_path}")
#     print("================================")


# if __name__ == "__main__":
#     parser = argparse.ArgumentParser()
#     parser.add_argument("--input", required=True)
#     parser.add_argument("--output", default="reports/evaluation_report.json")
#     parser.add_argument("--workers", type=int, default=4, help="Number of parallel workers")
#     args = parser.parse_args()

#     run(args.input, args.output, max_workers=args.workers)



import argparse
import json
import re
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

from openai import RateLimitError

from app.graph.workflow import zylo_graph
from app.evaluation.evaluator import evaluate_output


def load_jsonl(path):
    rows = []
    with open(path, "r", encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            if line.strip():
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise ValueError(f"Invalid JSON on line {line_number}: {exc}") from exc

    print(f"Loaded {len(rows)} rows")
    return rows


def call_with_retry(fn, *args, max_retries=6, **kwargs):
    for attempt in range(max_retries):
        try:
            return fn(*args, **kwargs)
        except RateLimitError as exc:
            if attempt == max_retries - 1:
                raise
            wait = 12
            match = re.search(r"try again in ([\d.]+)", str(exc))
            if match:
                wait = float(match.group(1)) + 1
            print(f"[RATE LIMIT] waiting {wait:.1f}s (attempt {attempt + 1}/{max_retries})")
            time.sleep(wait)


def process_row(row):
    """
    Process one dataset row.

    This function is executed in parallel by ThreadPoolExecutor.
    """
    row_id = row.get("id")
    print(f"[START] Processing example {row_id}")

    try:
        brief = row["brief"]

        # BEFORE: evaluate existing output
        before_eval = call_with_retry(
            evaluate_output, brief, row["generated_output"], use_llm_judge=True
        )

        # AFTER: execute fixed Zylo pipeline
        result = call_with_retry(zylo_graph.invoke, {"brief": brief})
        output = result["final_output"]

        # AFTER: evaluate fixed output
        after_eval = call_with_retry(
            evaluate_output, brief, output, use_llm_judge=True
        )

        print(f"[DONE] Processing example {row_id}")

        return {
            "id": row_id,
            "status": "success",
            "human_label": row.get("label"),
            "human_rewrite_notes": row.get("human_rewrite_notes"),
            "before_output": row["generated_output"],
            "before_evaluation": before_eval,
            "after_output": output,
            "after_evaluation": after_eval,
        }

    except Exception as exc:
        print(f"[ERROR] Example {row_id}: {type(exc).__name__}: {exc}")
        return {
            "id": row_id,
            "status": "error",
            "error_type": type(exc).__name__,
            "error": str(exc),
            "human_label": row.get("label"),
            "human_rewrite_notes": row.get("human_rewrite_notes"),
        }


def run(dataset_path, report_path, max_workers=1):
    rows = load_jsonl(dataset_path)
    results = []

    print(f"\nStarting evaluation with {max_workers} workers...")

    # PARALLEL PROCESSING
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(process_row, row): row.get("id") for row in rows}

        for future in as_completed(futures):
            row_id = futures[future]
            try:
                result = future.result()
                results.append(result)
                print(f"[COLLECTED] Example {row_id}")
            except Exception as exc:
                print(f"[FATAL ERROR] Example {row_id}: {exc}")
                results.append({
                    "id": row_id,
                    "status": "error",
                    "error_type": type(exc).__name__,
                    "error": str(exc),
                })

    # SORT RESULTS BY ID
    def sort_key(item):
        try:
            return int(item["id"])
        except Exception:
            return 999999

    results.sort(key=sort_key)

    print(f"\nCompleted {len(results)} examples")

    # ONLY SUCCESSFUL RESULTS
    successful_results = [r for r in results if r.get("status") == "success"]
    failed_results = [r for r in results if r.get("status") == "error"]

    print(f"Successful: {len(successful_results)}")
    print(f"Failed: {len(failed_results)}")

    # METRICS
    metrics = [
        "structural_validity",
        "usp_coverage",
        "audience_coverage",
        "customer_language_coverage",
        "llm_judge_score",
        "overall_score",
    ]

    def aggregate_for(key):
        agg = {}
        for metric in metrics:
            values = []
            for r in successful_results:
                evaluation = r.get(key)
                if not evaluation:
                    continue
                metric_values = evaluation.get("metrics", {})
                value = metric_values.get(metric)
                if value is not None:
                    values.append(value)

            agg[metric] = round(sum(values) / len(values), 4) if values else None
        return agg

    aggregate_before = aggregate_for("before_evaluation")
    aggregate_after = aggregate_for("after_evaluation")

    print("\nAggregate BEFORE:")
    print(json.dumps(aggregate_before, indent=2))

    print("\nAggregate AFTER:")
    print(json.dumps(aggregate_after, indent=2))

    # SHIP COUNTS
    ship_before = sum(r["before_evaluation"]["decision"] == "SHIP" for r in successful_results)
    ship_after = sum(r["after_evaluation"]["decision"] == "SHIP" for r in successful_results)

    no_ship_before = len(successful_results) - ship_before
    no_ship_after = len(successful_results) - ship_after

    print(f"\nSHIP before: {ship_before}")
    print(f"SHIP after: {ship_after}")

    # HUMAN LABEL AGREEMENT
    def harness_agrees_with_human(r, key):
        decision = r[key]["decision"]
        human = r.get("human_label")
        return (
            (decision == "SHIP" and human == "accept")
            or (decision == "NO_SHIP" and human == "reject")
        )

    if successful_results:
        harness_accuracy_before = sum(
            harness_agrees_with_human(r, "before_evaluation") for r in successful_results
        ) / len(successful_results)
    else:
        harness_accuracy_before = 0.0

    # REPORT
    report = {
        "dataset": str(dataset_path),
        "examples": len(results),
        "successful_examples": len(successful_results),
        "failed_examples": len(failed_results),
        "max_workers": max_workers,
        "aggregate_metrics_before": aggregate_before,
        "aggregate_metrics_after": aggregate_after,
        "ship_count_before": ship_before,
        "ship_count_after": ship_after,
        "no_ship_count_before": no_ship_before,
        "no_ship_count_after": no_ship_after,
        "harness_accuracy_vs_human_label": round(harness_accuracy_before, 4),
        "failed_rows": failed_results,
        "results": results,
    }

    # SAVE REPORT
    output_path = Path(report_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print("\n================================")
    print("Evaluation completed")
    print("================================")
    print(f"Examples: {len(results)}")
    print(f"Successful: {len(successful_results)}")
    print(f"Failed: {len(failed_results)}")
    print(f"SHIP before: {ship_before}")
    print(f"SHIP after: {ship_after}")
    print(f"Report: {output_path}")
    print("================================")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", default="reports/evaluation_report.json")
    parser.add_argument("--workers", type=int, default=1, help="Number of parallel workers")
    args = parser.parse_args()

    run(args.input, args.output, max_workers=args.workers)