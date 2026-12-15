# Wastewater Metagenomics QC Agent (Prototype)

A small Python demonstration of **deterministic wastewater sequencing quality control** with an optional LLM-based explanation layer using the OpenAI Responses API and function calling.

> **Status:** Demonstration only. This project is not a validated clinical or public-health laboratory workflow. Thresholds and sample values are illustrative, not operational recommendations. Do not use this prototype for specimen release, public health decisions, or regulated reporting.

## What it demonstrates

- Deterministic QC rules for Q30 percentage, paired-read counts and human DNA percentage.
- PASS/FAIL output and a predefined follow-up action.
- Offline operation without an API key, internet connection or model inference.
- An optional OpenAI API agent that invokes the same fixed Python QC function and explains its output, without modifying the thresholds.
- Minimal dependencies and standard-library unit tests for the QC rules.

## Quick start

Requires Python 3.9+ for the source code; the tests run with Python's standard library.

```bash
python3 wastewater_qc_agent.py
python3 -m unittest discover -s tests -v
```

For the optional live API demonstration:

```bash
python3 -m pip install -r requirements.txt
export OPENAI_API_KEY='YOUR_API_KEY'  # Do not commit this value or paste it in tickets
python3 wastewater_qc_agent.py --live
```

The live path specifies `gpt-5.6` in the current source. It requires an account with access to that model and a compatible OpenAI Python SDK. If unavailable, use the offline mode or change the model to one available to your account.

### Live OpenAI API Example

The example below demonstrates the agent evaluating a
synthetic wastewater sequencing sample using the OpenAI
Responses API and deterministic Python QC rules.

![Live wastewater QC agent output](images/qc_live_demo.png)

**Result:** FAIL

All three QC metrics failed their illustrative thresholds.
The agent recommended holding the sample for scientist review.

## Limitations
- Uses synthetic sample data for demonstration purposes.
- This is a proof of concept, not a production deployment.
- QC rules are deterministic; the LLM calls the QC evaluation tool and explains the results.
- Database integration, Nextflow execution, and production-scale validation are not included.
