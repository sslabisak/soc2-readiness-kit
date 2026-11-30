# SOC 2 Readiness Kit

How I would get an AI software company ready for its SOC 2 audit, shown on one fictional company. It holds a readiness plan, a control matrix mapped to three frameworks, and working scripts that run a user access review, log evidence, and score readiness each quarter.

The company, Sedgewren, is invented. So are its people and its data.

The same material is easier to read on the site: [soc2-readiness-kit.pplx.app](https://soc2-readiness-kit.pplx.app)

## Run it

You need Python 3.9 or later. There is nothing to install.

```bash
git clone https://github.com/sslabisak/soc2-readiness-kit.git
cd soc2-readiness-kit
./run-sample.sh
```

That one command rebuilds everything in `sample-output/` from `sample-data/`:

```text
1. Access review on the October 5 exports
2026-Q3: reviewed 64 accounts across 4 systems; 12 exceptions (5 high, 5 medium, 2 low).
Wrote population.csv, findings.csv, and review-record.md to sample-output/access-review-2026-Q3
2. Follow-up on the October 19 exports (exits 1 when a decision is overdue)
10 closed, 1 accepted, 0 open, 1 overdue
3. File the review and the follow-up as evidence
4. Log evidence in the manifest and verify the hashes
Logged 34 new files; manifest now holds 34.
Checked 34 files: 0 problems.
5. Readiness scorecard (exits 1 when evidence is missing)
2026-Q3: 31 of 32 operating controls have evidence; 0 criteria unmapped.
MISSING  VN-01  Vendor inventory; review records
```

To run the tests:

```bash
python3 -m unittest discover -b tests
```

## What to look at first

| If you have | Open |
|---|---|
| Two minutes | [`sample-output/access-review-2026-Q3/review-record.md`](sample-output/access-review-2026-Q3/review-record.md), the record an auditor would test |
| Five minutes | [`docs/03-access-review.md`](docs/03-access-review.md), what the review found and why it reads every system |
| Ten minutes | [`scripts/access_review.py`](scripts/access_review.py) and [`tests/test_access_review.py`](tests/test_access_review.py) |

## What is here

| Folder | What it holds |
|---|---|
| [`docs/`](docs/) | The written work: readiness plan, control matrix, access review, evidence, working with the auditor, AI and health data |
| [`controls/`](controls/) | `control-matrix.csv`: 39 controls, each with an owner, a schedule, its evidence, and its mapping to SOC 2, ISO/IEC 27001, and the HIPAA Security Rule. `criteria-in-scope.csv`: the 38 criteria in scope |
| [`scripts/`](scripts/) | Four scripts, described below |
| [`tests/`](tests/) | 19 automated tests |
| [`sample-data/`](sample-data/) | An HR roster, a role matrix, account exports from four systems on two dates, and a folder of evidence files. All invented |
| [`sample-output/`](sample-output/) | What the scripts wrote from that data |

## The scripts

| Script | What it does |
|---|---|
| [`access_review.py`](scripts/access_review.py) | Reads the HR roster and one account export per system. Flags departed people who still have access, accounts that match nobody, missing multi-factor authentication, privileges outside the approved roles, service accounts with no owner, and dormant accounts. Writes the full population, the exceptions, and a review record that lists the hash of every input file |
| [`followup.py`](scripts/followup.py) | Runs the same rules on later exports and marks each exception Closed, Open, Overdue, or Accepted, so the review proves its own follow-through |
| [`collect_evidence.py`](scripts/collect_evidence.py) | Logs evidence files in a manifest that only grows, with a SHA-256 hash for each. `verify` re-reads every file and names any that changed |
| [`control_status.py`](scripts/control_status.py) | Compares the control matrix to the evidence log. Names any operating control with no evidence for the quarter, and any criterion in scope with no control |

Each system is described in one configuration file, [`systems.json`](sample-data/2026-10-05/systems.json), which names its export file and its columns. Adding a system means adding an entry there, not changing the code.

## How it was built

I built the scripts with an AI coding assistant, and they are covered by 19 automated tests. They use only the Python standard library, so there is nothing to install and nothing to audit but the code itself.

A check runs on every change: the tests, then `run-sample.sh`, then a comparison that fails if the committed outputs differ from what the scripts produce.

## What it does not do yet

- It reads exported files, not live systems. Exports keep the inputs visible and hashable, and they work on day one with any system. Pulling the same lists through each system's interface on a schedule is the next step.
- It does not decide. It finds exceptions and proves follow-through. A person with authority decides, and the record shows who.
- It is not a SOC 2 report. Only an independent CPA firm can issue one.

## Author

Sara Slabisak, MD, JD, Esq.<br>
Portland, OR and Dallas-Fort Worth, TX | Remote<br>
[sara@saraslabisak.net](mailto:sara@saraslabisak.net) | (972) 832-0949 | [linkedin.com/in/saraslabisak](https://www.linkedin.com/in/saraslabisak)

See [NOTICE.md](NOTICE.md) for terms of use.
