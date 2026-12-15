"""Small wastewater metagenomics QC-agent demonstration.

Run locally without an API call:
    python3 wastewater_qc_agent.py

Run with the OpenAI Responses API:
    python3 wastewater_qc_agent.py --live
"""

from __future__ import annotations

import argparse
import json
import os
from typing import Any


Q30_MINIMUM = 80.0
READ_PAIRS_MINIMUM_MILLIONS = 10.0
HUMAN_DNA_MAXIMUM = 40.0


def evaluate_wastewater_qc(
    sample_id: str,
    q30_percent: float,
    read_pairs_millions: float,
    human_dna_percent: float,
) -> dict[str, Any]:
    """Apply fixed, preapproved QC thresholds to one sample."""
    failures: list[str] = []

    if q30_percent < Q30_MINIMUM:
        failures.append(f"Q30 is below {Q30_MINIMUM:.0f}%")

    if read_pairs_millions < READ_PAIRS_MINIMUM_MILLIONS:
        failures.append(
            f"Read count is below {READ_PAIRS_MINIMUM_MILLIONS:.0f} million pairs"
        )

    if human_dna_percent > HUMAN_DNA_MAXIMUM:
        failures.append(f"Human DNA exceeds {HUMAN_DNA_MAXIMUM:.0f}%")

    return {
        "sample_id": sample_id,
        "status": "FAIL" if failures else "PASS",
        "failures": failures,
        "approved_action": (
            "Hold sample and request scientist review"
            if failures
            else "Continue metagenomics analysis"
        ),
    }


QC_TOOL = {
    "type": "function",
    "name": "evaluate_wastewater_qc",
    "description": (
        "Evaluate one wastewater sequencing sample using fixed, "
        "preapproved laboratory QC thresholds."
    ),
    "parameters": {
        "type": "object",
        "properties": {
            "sample_id": {"type": "string"},
            "q30_percent": {"type": "number"},
            "read_pairs_millions": {"type": "number"},
            "human_dna_percent": {"type": "number"},
        },
        "required": [
            "sample_id",
            "q30_percent",
            "read_pairs_millions",
            "human_dna_percent",
        ],
        "additionalProperties": False,
    },
    "strict": True,
}


def explain_qc_result(result: dict[str, Any]) -> str:
    """Create a local explanation when no live AI call is requested."""
    if result["status"] == "PASS":
        return (
            f"Sample {result['sample_id']} passed QC. "
            f"Next action: {result['approved_action']}."
        )

    reasons = "; ".join(result["failures"])
    return (
        f"Sample {result['sample_id']} failed QC: {reasons}. "
        f"Next action: {result['approved_action']}."
    )


def run_offline(sample: dict[str, Any]) -> None:
    """Demonstrate the deterministic portion without calling an AI API."""
    print("1. Sample submitted to QC")
    print(json.dumps(sample, indent=2))

    result = evaluate_wastewater_qc(**sample)
    print("\n2. Python QC function result")
    print(json.dumps(result, indent=2))

    print("\n3. Local explanation (no AI API call)")
    print(explain_qc_result(result))


def run_live(sample: dict[str, Any]) -> None:
    """Let the model call the QC function and interpret its result."""
    if not os.environ.get("OPENAI_API_KEY"):
        raise SystemExit(
            "OPENAI_API_KEY is not configured. Set it in your shell; "
            "do not paste the key into this script."
        )

    try:
        from openai import OpenAI
    except ImportError as exc:
        raise SystemExit(
            "The OpenAI package is missing. Install it with: pip install openai"
        ) from exc

    client = OpenAI()
    input_list: list[Any] = [
        {
            "role": "user",
            "content": "Evaluate this wastewater sample: " + json.dumps(sample),
        }
    ]

    first_response = client.responses.create(
        model="gpt-5.6",
        instructions=(
            "You are a wastewater metagenomics QC agent. "
            "Call the QC tool exactly once. Never modify the approved thresholds."
        ),
        input=input_list,
        tools=[QC_TOOL],
        tool_choice={"type": "function", "name": "evaluate_wastewater_qc"},
        parallel_tool_calls=False,
    )

    input_list += first_response.output
    tool_was_called = False

    for item in first_response.output:
        if item.type != "function_call" or item.name != "evaluate_wastewater_qc":
            continue

        tool_was_called = True
        arguments = json.loads(item.arguments)
        result = evaluate_wastewater_qc(**arguments)
        input_list.append(
            {
                "type": "function_call_output",
                "call_id": item.call_id,
                "output": json.dumps(result),
            }
        )

    if not tool_was_called:
        raise RuntimeError("The model did not request the QC function.")

    final_response = client.responses.create(
        model="gpt-5.6",
        instructions=(
            "Explain the QC result concisely and state the approved next action. "
            "Do not change any QC threshold."
        ),
        input=input_list,
        tools=[QC_TOOL],
        tool_choice="none",
    )

    print(final_response.output_text)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Evaluate one wastewater metagenomics sample."
    )
    parser.add_argument("--live", action="store_true", help="Use the OpenAI API")
    parser.add_argument("--sample-id", default="WW-001")
    parser.add_argument("--q30", type=float, default=72.0)
    parser.add_argument("--read-pairs", type=float, default=8.0)
    parser.add_argument("--human-dna", type=float, default=45.0)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    sample = {
        "sample_id": args.sample_id,
        "q30_percent": args.q30,
        "read_pairs_millions": args.read_pairs,
        "human_dna_percent": args.human_dna,
    }

    if args.live:
        run_live(sample)
    else:
        run_offline(sample)


if __name__ == "__main__":
    main()
