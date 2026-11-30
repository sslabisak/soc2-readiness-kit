# Working with the Auditor

The audit goes well when the firm finds what the company already told it. This document covers who does what, how to choose the report, what the request list looks like, and how to handle a control that failed.

## Who does what

A SOC 2 examination is performed by an independent CPA firm. The AICPA describes SOC as ["a suite of service offerings CPAs may provide"][aicpa-soc2]. The firm is not a consultant on its own audit, and the company is not a bystander.

| The company | The audit firm |
|---|---|
| Decides which criteria and systems are in scope | Confirms the scope can be examined |
| Designs and runs the controls | Tests the controls |
| Writes the description of its system | Reads the description against what it sees |
| Collects and keeps evidence | Requests and inspects evidence |
| States that its description and controls are accurate | Gives an opinion |
| Fixes what fails | Reports what failed |

I have led the company's side of this work: a SOC 2 readiness campaign. I am not a CPA and I do not give the opinion. My job is to make sure that when the firm arrives, each control has an owner, has run, and has evidence.

## Type 1 and Type 2

Audit firms describe the two reports this way: a Type 1 report addresses whether controls are suitably designed as of a specific date, and a Type 2 report addresses design and operating effectiveness [over a period of time][linford].

| | Type 1 | Type 2 |
|---|---|---|
| **Question** | Are the controls designed to meet the criteria? | Did they also work, every time, over the period? |
| **Timing** | One date | A period, typically [3 to 12 months][bmss] |
| **What the firm tests** | That each control exists and is designed well | Samples from across the period |
| **What it takes from the company** | Every control in place on the date | Every control running, with evidence, for the whole period |

The practical difference is that a Type 2 has no good days and bad days. One quarter with no access review would be an exception in the report. This is why the [evidence scorecard](04-evidence.md#the-scorecard) runs every quarter and not once before the audit.

## Choosing the firm

I would ask each firm five questions:

1. Who will do the fieldwork, and have they audited a company that sells AI software?
2. How do you sample? Tell me the sample sizes now so that I can collect to them.
3. Will you accept evidence from our scripts and logs, and what would you need to rely on them?
4. Can you also report on the HIPAA Security Rule, or map our controls to it, in the same engagement?
5. What is the timeline from the end of the period to the report, and what slows it down?

The third question matters most for a small team. If the firm will rely on a script's output, it will want to see how the script works and that changes to it are reviewed. The scripts here are short, tested, and under change control for that reason.

## The request list

Before fieldwork the firm sends a list of what it wants. I do not wait for it. Most requests can be predicted from the control matrix, so I assemble the answers during the readiness review and treat the firm's list as a check on mine.

| Likely request | Control | Where the answer is | Ready |
|---|---|---|---|
| List of all employees and contractors, with start and end dates, for the period | HR-01, HR-03 | HR roster export | Ready |
| List of all user accounts on each system in scope | AC-03 | `population.csv` from the access review | Ready |
| Evidence of the quarterly access review, including what was done with each exception | AC-03 | Review record, decisions, follow-up report | Ready |
| For a sample of leavers, evidence that access was removed on time | HR-03 | Offboarding tickets; access review exceptions | In progress |
| For a sample of new hires, background check and training | HR-01, HR-02 | Completion logs | Ready |
| For a sample of production changes, approval and test results | CH-01 | Merged pull requests | Ready |
| Security policies and evidence of approval | GV-01 | Policy set with approval record | Ready |
| Risk assessment | GV-03 | Risk register and minutes | Ready |
| Vendor list and evidence of review for critical vendors | VN-01 | Vendor inventory; review records | Gap |
| Incident log and one incident worked start to finish | OP-02 | Incident log; exercise record | Ready |
| Backup configuration and a restore test | OP-03 | Backup job report; restore test record | Ready |
| Penetration test report and what was fixed | IN-04 | Report; fix tickets | In progress |
| How customer data is kept separate between customers | DT-03 | Isolation test results | Ready |
| How model providers are prevented from training on customer data | AI-01, AI-02 | Provider agreements; retention settings; opt-in list | Ready |

## When a control has failed

Every company has exceptions. What matters is who found them.

The departed engineer whose accounts stayed open for 52 days is an exception. I would not hide it or wait to see whether the sample catches it. I would give the firm the whole story: the company's own review found it, the accounts were removed, activity since his last day was checked, and the offboarding checklist was fixed. The firm can then describe a control that worked.

For any failed control I prepare four things: what happened, how it was found, what was done about that instance, and what changed so that it does not happen again.

## After the report

- **Keep running.** The next period starts the day the last one ends.
- **Reuse the report.** Most customer security questionnaires ask what the report already answers. I map the common questions to report sections once.
- **Tell customers what changed.** A new vendor that handles customer data, or a new model provider, goes on the public list before it goes live. See VN-03.
- **Add frameworks from the same controls.** The [crosswalk](02-control-matrix.md#one-set-of-controls-three-frameworks) shows how far these controls already reach toward ISO/IEC 27001 and the HIPAA Security Rule.

[aicpa-soc2]: https://www.aicpa-cima.com/topic/audit-assurance/audit-and-assurance-greater-than-soc-2
[bmss]: https://www.bmss.com/soc-type-i-vs-type-ii-what-is-the-difference-and-which-do-you-need/
[linford]: https://linfordco.com/blog/what-is-soc-2/
