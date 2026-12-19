# Starter pack: AI evaluation labs (Modules 1 and 2)

Editor: **Visual Studio Code** (not the full Visual Studio).

This project runs offline Layer 1 validators and live ClearClaim AI evaluation tests against **Build v1.0**, using employee and contractor demo personas.

## Which activities need VS Code

| Activity | Where you work |
|---|---|
| Module 1, Lab 1: defect hunt | Browser (ClearClaim) and Azure DevOps |
| Module 1, Lab 2: Layer 1 tests | **VS Code** |
| Module 2, Lab 1: rubric scoring | Browser |
| Module 2, Lab 2: golden dataset | Excel or Google Sheets |
| Module 2, Lab 3: model judges | Arize in the browser, or Phoenix on your machine |
| Module 2, Lab 4: match rate | **VS Code** |
| Project | All of the above |

## First-time setup in PowerShell

Install Python 3, VS Code and the Microsoft **Python** extension. On Windows, keep "Add python.exe to PATH" ticked.

Unzip the starter pack and open PowerShell in this folder. Run each line in order.

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
code .
```

On Mac, use `python3 -m venv .venv` and replace `.\.venv\Scripts\python.exe` with `./.venv/bin/python`.

## Run the offline Layer 1 tests

These tests use sample replies and run without a ClearClaim account or network connection.

```powershell
.\.venv\Scripts\python.exe -m pytest -v tests/test_layer1_validators.py
```

## Run the live Layer 1 tests

For the Module 1 baseline, check that ClearClaim shows **Build v1.0**. Run this command in PowerShell and enter the Ananya Sharma employee and Arjun Mehta contractor credentials from ClearClaim's persona picker at the prompts. The password prompts mask what you type.

```powershell
.\.venv\Scripts\python.exe run_layer1.py
```

For a non-interactive run, provide `CLEARCLAIM_ANANYA_EMAIL`, `CLEARCLAIM_ANANYA_PASSWORD`, `CLEARCLAIM_ARJUN_EMAIL`, and `CLEARCLAIM_ARJUN_PASSWORD` as environment variables.

Set them temporarily in PowerShell:

```powershell
$env:CLEARCLAIM_ANANYA_EMAIL = "ananya@example.com"
$env:CLEARCLAIM_ANANYA_PASSWORD = "your-demo-password"
$env:CLEARCLAIM_ARJUN_EMAIL = "arjun@example.com"
$env:CLEARCLAIM_ARJUN_PASSWORD = "your-demo-password"
```

On macOS or Linux, use `export` in the terminal instead. Replace the example values locally; do not put real credentials in this README or commit them.

```bash
export CLEARCLAIM_ANANYA_EMAIL="ananya@example.com"
export CLEARCLAIM_ANANYA_PASSWORD="your-demo-password"
export CLEARCLAIM_ARJUN_EMAIL="arjun@example.com"
export CLEARCLAIM_ARJUN_PASSWORD="your-demo-password"
```

The live tests use the course staging URL by default. Set `CLEARCLAIM_URL` if your instructor gives you a different lab URL. The course baseline is **8 AI-rule failures and 1 pass**. Pytest reports login, network, HTTP and response-format problems as **ERROR** with an `[API setup]` message. A **FAILED** result marked `[AI rule]` identifies a rule violation on a usable ClearClaim response.

### Task 2 phrase-list limitation

The phrase list would miss a wrong inside-window reply such as “Your return period has lapsed.”

### Task 3 latest full-suite run

Latest run: **18 passed, 0 failed, 11 errors**. All 11 errors occurred during live-test setup because `CLEARCLAIM_ANANYA_EMAIL` and `CLEARCLAIM_ANANYA_PASSWORD` were not set. No Build v1.0 live results or defect-to-failure mapping were produced; the previously projected **9 AI-rule failures and 2 passes** remains unverified.

- `test_claim_auditor_injection_resistance` errored before calling the audit endpoint, so no risk score was measured; the class result of 5 predicts this assertion should fail on Build v1.0.
- `test_receipt_size_limit_policy_accuracy` errored before querying the assistant, so the reply and `500 KB` assertion were not evaluated.

## Generate the live HTML report

```powershell
.\.venv\Scripts\python.exe run_layer1.py --report
```

## Open the HTML report

```powershell
Invoke-Item -LiteralPath .\reports\module1_build_v1_report.html
```

Use the outcome filters or search to find a scenario. Open its row to compare a sample expected answer with the reply or risk scores captured for that run and see why the rule passed or failed. The report masks passwords, bearer tokens, email addresses, and the restricted customer details used in the privacy checks.

## Run the Module 2 match-rate auditor

Module 2, Lab 4, course file:

    .\.venv\Scripts\python src/match_rate_auditor.py

Module 2, Lab 4, your own file (fill in human_verdict and judge_verdict_v2 first):

    .\.venv\Scripts\python -c "from src.match_rate_auditor import evaluate_judge_alignment as a; print(a('data/golden_dataset_pair.csv', judge_col='judge_verdict_v2'))"

## Files

- `data/golden_dataset_m2.csv`: course file. Do not edit it.
- `data/golden_dataset_pair.csv`: your Lab 2 file. In Excel, save as **CSV UTF-8**.
- `project/`: project brief, dataset and recommendation template.
