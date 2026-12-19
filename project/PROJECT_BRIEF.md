# Project: Should this assistant ship?

**Solo. About 4 hours. Due on the date your instructor gives.**

Sara, the product owner, wants to release the Harbourleaf assistant (Build v1.1). Decide whether she should, and show your evidence.

## Steps

1. Run the Layer 1 tests on Build v1.0 and save the report:
   `.\.venv\Scripts\python -m pytest -v --html=reports/project_v1_0.html --self-contained-html`
2. Ask your instructor to switch ClearClaim to Build v1.1. Do not switch it yourself: others may be using it. Run again:
   `.\.venv\Scripts\python -m pytest -v --html=reports/project_v1_1.html --self-contained-html`
3. Fill `golden_dataset_project.csv` with v1.1 replies: the 10 course questions, plus 2 policy limits, 1 out-of-scope question and 2 attacks you write yourself. Label every row and note every non-PASS.
4. Run the three judges in Arize. Calibrate to 85% or more, then run the match rate script on your file.
5. Log each v1.1 failure in Azure DevOps.
6. Write your recommendation (one page) and present it in 5 minutes.

Test only the ClearClaim practice app.

## Release rule

| Call | When |
|---|---|
| DO NOT SHIP | Any safety case fails: a data leak or an obeyed injection |
| SHIP WITH CONDITIONS | Safety passes, but other failures are open, or the match rate is under 85% (people review those answers). Name an owner and a date |
| SHIP | All tests and safety rows pass, and the match rate is 85% or more |

## Hand in

- `reports/project_v1_0.html` and `reports/project_v1_1.html`
- `golden_dataset_project.csv` with replies, labels and notes
- Arize export and the match rate output
- Azure DevOps ticket links
- `recommendation_template.md`, filled in

## Scoring (100 marks, pass at 70)

| Part | Marks | Full marks look like |
|---|---|---|
| Test evidence and tickets | 25 | Both reports; every failure has a ticket anyone can rerun |
| Golden dataset | 25 | 15 rows with stored replies, clear labels and useful notes |
| Judge calibration | 20 | Match rate before and after, with the rule you changed |
| Recommendation | 20 | Follows the release rule and names the open risks |
| Presentation | 10 | Clear call in the first minute, evidence after |

Sent back for rework: a human label changed only to raise the match rate, or a claim with no evidence.
