# Evidence

Evidence is what turns "we do that" into something an auditor can test. Each file is named for its control and date, logged with a hash, and counted on a scorecard, so missing evidence shows up in the quarter it was due.

## Three rules for every file

1. **Its name says what it proves.** `AC-03__access-review-record__2026-10-05.md` is control AC-03, an access review record, dated October 5, 2026. A file that does not follow the pattern, or names a control that does not exist, is rejected.
2. **It is hashed when it is logged.** The log records a SHA-256 hash for each file. If a file is edited later, the check fails.
3. **It comes from the system, not from memory.** An export or a report beats a screenshot. A screenshot beats a statement.

My evidence habits come from litigation, where every record needs a source, a date, and a custodian, and where the other side is paid to find the weak one.

## The log

`collect_evidence.py` reads a drop folder and adds each new file to a log. The log only grows: a file already logged is skipped, and nothing is rewritten.

| Control | Evidence date | File | SHA-256 |
|---|---|---|---|
| AC-03 | 2026-10-19 | `AC-03__access-review-follow-up__2026-10-19.md` | `764c408968074b96…` |
| AC-03 | 2026-10-05 | `AC-03__access-review-record__2026-10-05.md` | `13a26b71be3551aa…` |
| AI-01 | 2026-09-22 | `AI-01__model-provider-retention-settings__2026-09-22.json` | `898fba1197e623e3…` |
| CH-01 | 2026-09-29 | `CH-01__branch-protection-settings__2026-09-29.json` | `767ed36b065bb05b…` |
| CH-01 | 2026-09-30 | `CH-01__merged-pull-request-sample__2026-09-30.csv` | `bfef0abfdd79c224…` |
| OP-03 | 2026-09-30 | `OP-03__backup-job-report__2026-09-30.csv` | `f552ca49007dde5c…` |

The log for the third quarter holds 34 files.

## Checking that nothing changed

One command re-reads every logged file and compares its hash.

```text
$ python3 scripts/collect_evidence.py verify --manifest sample-output/evidence/manifest.csv
Checked 34 files: 0 problems.
```

If someone edits a file after it was logged, the same command names it and exits with an error:

```text
$ python3 scripts/collect_evidence.py verify --manifest sample-output/evidence/manifest.csv
CHANGED  sample-data/evidence-drop/2026-Q3/OP-03__backup-job-report__2026-09-30.csv
Checked 34 files: 1 problem.
```

The right way to correct evidence is to add a new dated file and keep the old one.

## The scorecard

`control_status.py` compares the control matrix to the log. It expects evidence from every operating control each quarter, or once a year in a named quarter for annual controls.

```text
$ python3 scripts/control_status.py --period 2026-Q3 \
    --controls controls/control-matrix.csv --criteria controls/criteria-in-scope.csv \
    --manifest sample-output/evidence/manifest.csv --out sample-output/scorecard-2026-Q3.md
2026-Q3: 31 of 32 operating controls have evidence; 0 criteria unmapped.
MISSING  VN-01  Vendor inventory; review records
```

Here is what the scorecard sends to leadership as needing attention:

| Control | Owner | State | What is expected |
|---|---|---|---|
| VN-01 | Compliance Manager | Evidence missing | Vendor inventory; review records |
| HR-03 | People Operations Lead | In progress | Offboarding tickets; access review exceptions |
| AC-05 | Site Reliability Engineer | In progress | Access grant log; sample of tickets |
| AC-06 | Site Reliability Engineer | In progress | Service account inventory; rotation log |
| IN-04 | Security Engineer | In progress | Scan summaries; fix tickets; penetration test report |
| OP-04 | Chief Technology Officer | Planned | Test record; updated plan |
| DT-02 | Site Reliability Engineer | In progress | Deletion job logs; confirmations sent |
| AI-03 | Machine Learning Engineer | In progress | Redaction test results; retention configuration |

The one operating control with no evidence is the vendor review. The reviews happened, but the records were kept in email and never filed. That is a common way to fail a control that was in fact performed, and it is cheap to fix in October and costly to discover in fieldwork.

## What is collected, and when

| When | What | Controls |
|---|---|---|
| **Continuously, by the systems** | Pull request approvals, deployment history, access grant logs, security alerts, backup job results | CH-01, CH-03, AC-05, OP-01, OP-03 |
| **On each event** | Joining and leaving tickets, access requests, vendor reviews, incidents, model and prompt releases with their test results | HR-01, HR-03, AC-02, VN-01, OP-02, AI-04 |
| **Monthly** | Deletion job results, the list of staff who reviewed conversations | DT-02, AI-06 |
| **Quarterly** | Access review and follow-up, restore test, service account inventory, commitment register, scorecard and leadership report | AC-03, AC-04, AC-06, OP-03, DT-04, GV-04 |
| **Yearly** | Policy approval, risk assessment, incident exercise, continuity test, penetration test, training and policy acknowledgment | GV-01, GV-03, OP-02, OP-04, IN-04, HR-02, GV-05 |

## How long to keep it

Keep evidence at least through the report period and the audit that covers it. Where the company handles health information for a customer, the HIPAA Security Rule sets a longer floor for the documentation it requires: [six years][hipaa-316] from the date a document was created or was last in effect, whichever is later. I keep one retention rule for all evidence at the longer period, because sorting files by which rule applies costs more than the storage.

[hipaa-316]: https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-C/part-164/subpart-C/section-164.316
