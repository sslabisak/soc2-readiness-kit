# Control Matrix

39 controls. Each has one owner, a schedule, the evidence that proves it ran, and the criteria it answers. The same table is a spreadsheet file in the repository, and the scripts read from it.

## How to read it

A control is a sentence someone could check. "Access is managed" cannot be checked. "Every account is reviewed each quarter, and each exception is decided and tracked to closure" can.

Each row answers five questions an auditor will ask: what the control is, who owns it, how often it runs, what proves it ran, and which criterion it meets.

- **Operating** means the control has run and left evidence.
- **In progress** means it is being built, with an owner and a date.
- **Planned** means it is scheduled for a later quarter.

The criteria numbers come from the AICPA's [Trust Services Criteria][tsc]. The AI controls map to the same criteria as everything else, because the criteria do not mention AI. See [AI and health data](06-ai-and-health-data.md).

## The controls

Status as of Monday, October 19, 2026. The same table is in [control-matrix.csv](../controls/control-matrix.csv), which the scripts read.

### Governance

| ID | Control | Owner | Frequency | Evidence | SOC 2 criteria | Status |
|---|---|---|---|---|---|---|
| GV-01 | Information security policies are approved by the CEO each year and published to all staff. | Compliance Manager | Annual | Approved policy set with the approval record | CC5.3, CC2.2 | Operating |
| GV-02 | A named security officer and a named compliance owner hold documented responsibilities. | Chief Executive Officer | Annual | Signed role descriptions; organization chart | CC1.3 | Operating |
| GV-03 | Risks are assessed each year, including fraud risk and significant changes, and recorded in a register with an owner and a treatment for each. | Head of Security | Annual | Risk register; assessment minutes | CC3.1, CC3.2, CC3.3, CC3.4 | Operating |
| GV-04 | Control performance and open exceptions are reported to the leadership team each quarter, and the control matrix is updated to match. Checked by `control_status.py`. | Compliance Manager | Quarterly | Quarterly report; meeting minutes | CC1.2, CC2.1, CC4.1, CC4.2, CC5.1 | Operating |
| GV-05 | Staff acknowledge the code of conduct and the security policies at hire and each year, and violations follow a written sanctions process. | People Operations Lead | At hire and annual | Acknowledgment report | CC1.1, CC1.5 | Operating |

### People

| ID | Control | Owner | Frequency | Evidence | SOC 2 criteria | Status |
|---|---|---|---|---|---|---|
| HR-01 | Background checks are completed before a new hire's start date. | People Operations Lead | Per hire | Completion log, without the report contents | CC1.4 | Operating |
| HR-02 | Security and privacy training is completed within 30 days of hire and each year after. | People Operations Lead | At hire and annual | Training completion report | CC1.4, CC2.2 | Operating |
| HR-03 | Access to every system is removed within one business day of a person's last day, including systems outside single sign-on. Checked by `access_review.py`. | People Operations Lead | Per departure | Offboarding tickets; access review exceptions | CC6.2, CC6.3 | In progress |

### Access

| ID | Control | Owner | Frequency | Evidence | SOC 2 criteria | Status |
|---|---|---|---|---|---|---|
| AC-01 | Single sign-on with multi-factor authentication is required for every in-scope system. Checked by `access_review.py`. | Head of Security | Continuous | Identity provider policy export; access review record | CC6.1 | Operating |
| AC-02 | Access is granted on an approved request that names the role. | Site Reliability Engineer | Per request | Sample of access tickets | CC6.2, CC6.3 | Operating |
| AC-03 | Every account on every in-scope system is reviewed each quarter, and each exception is decided and tracked to closure. Checked by `access_review.py; followup.py`. | Head of Security | Quarterly | Review record; findings; decisions; follow-up report | CC6.2, CC6.3, CC4.1 | Operating |
| AC-04 | Privileged roles are limited to the departments approved in the role matrix. Checked by `access_review.py`. | Head of Security | Quarterly | Role matrix; access review record | CC6.1, CC6.3 | Operating |
| AC-05 | Access to customer conversation data in production is granted for a ticketed purpose, expires automatically, and is logged. | Site Reliability Engineer | Per request | Access grant log; sample of tickets | CC6.1, CC6.3, C1.1 | In progress |
| AC-06 | Service accounts and API keys are inventoried, each has a current owner, and credentials are rotated on a schedule. Checked by `access_review.py`. | Site Reliability Engineer | Quarterly | Service account inventory; rotation log | CC6.1 | In progress |

### Infrastructure

| ID | Control | Owner | Frequency | Evidence | SOC 2 criteria | Status |
|---|---|---|---|---|---|---|
| IN-01 | Company laptops are managed: disk encryption, screen lock, automatic patching, and malware protection. | Security Engineer | Continuous | Device management compliance report | CC6.7, CC6.8 | Operating |
| IN-02 | Customer data is encrypted in transit and at rest. | Site Reliability Engineer | Continuous | Configuration export; transport security scan | CC6.1, CC6.7 | Operating |
| IN-03 | Production has no publicly reachable administrative ports, and network rules change only by reviewed pull request. | Site Reliability Engineer | Continuous | Network rule export; change history | CC6.6 | Operating |
| IN-04 | Systems are scanned for vulnerabilities each week; critical findings are fixed within 7 days and high findings within 30; an independent penetration test runs each year. | Security Engineer | Weekly and annual | Scan summaries; fix tickets; penetration test report | CC7.1 | In progress |

### Change

| ID | Control | Owner | Frequency | Evidence | SOC 2 criteria | Status |
|---|---|---|---|---|---|---|
| CH-01 | Every production change is a pull request approved by a second engineer with passing tests, and the main branch is protected. | Chief Technology Officer | Per change | Branch protection settings; sample of merged pull requests | CC8.1, CC5.2 | Operating |
| CH-02 | Development, test, and production are separate, and customer data is not used in development or test. | Chief Technology Officer | Continuous | Environment inventory; data handling standard | CC8.1, C1.1 | Operating |
| CH-03 | Infrastructure is defined in code, and emergency changes are reviewed within two business days. | Site Reliability Engineer | Per change | Infrastructure repository history; emergency change log | CC8.1, CC7.1 | Operating |

### Operations

| ID | Control | Owner | Frequency | Evidence | SOC 2 criteria | Status |
|---|---|---|---|---|---|---|
| OP-01 | Security logs from production and the identity provider go to one place, alert on defined events, and are kept for 12 months. | Security Engineer | Continuous | Log source inventory; alert rules; one alert with its response | CC7.2 | Operating |
| OP-02 | Incidents follow a written response plan, the plan is exercised each year, and every incident is documented with its cause and follow-up. | Head of Security | Per event and annual | Exercise record; incident log | CC7.3, CC7.4, CC7.5 | Operating |
| OP-03 | Production data is backed up daily, and a restore is tested each quarter. | Site Reliability Engineer | Daily and quarterly | Backup job report; restore test record | A1.2, A1.3 | Operating |
| OP-04 | The business continuity and disaster recovery plan is tested each year. | Chief Technology Officer | Annual | Test record; updated plan | CC9.1, A1.3 | Planned |
| OP-05 | Capacity and uptime are monitored against the service level commitment and published on a status page. | Site Reliability Engineer | Continuous | Uptime report; capacity review notes | A1.1 | Operating |

### Vendors

| ID | Control | Owner | Frequency | Evidence | SOC 2 criteria | Status |
|---|---|---|---|---|---|---|
| VN-01 | Vendors are inventoried and tiered by risk, reviewed before onboarding, and the audit reports of critical vendors, including the cloud host that provides physical security, are reviewed each year. | Compliance Manager | Per vendor and annual | Vendor inventory; review records | CC9.2, CC6.4 | Operating |
| VN-02 | Vendors that handle customer data sign security, confidentiality, and breach notice terms, and a business associate agreement where protected health information is involved. | Compliance Manager | Per contract | Contract checklist; index of signed agreements | CC9.2, C1.1 | Operating |
| VN-03 | A public list of subprocessors is kept current, and customers are told before a new one is added. | Compliance Manager | Per change | Subprocessor page history; customer notices | CC2.3, CC9.2 | Operating |

### Data

| ID | Control | Owner | Frequency | Evidence | SOC 2 criteria | Status |
|---|---|---|---|---|---|---|
| DT-01 | Data is classified, customer conversation data is handled as Confidential, and customers that send protected health information are flagged. | Head of Security | Annual | Classification standard; customer flag report | C1.1 | Operating |
| DT-02 | Customer data is deleted on the schedule in each contract and within 30 days of termination, with written confirmation to the customer. | Site Reliability Engineer | Monthly and per event | Deletion job logs; confirmations sent | C1.2, CC6.5 | In progress |
| DT-03 | Customer isolation is tested on every release: one customer's data cannot be retrieved in another customer's session. | Chief Technology Officer | Per release | Isolation test results | CC6.1, C1.1 | Operating |
| DT-04 | Commitments made to customers in the security page, data processing agreement, service level agreement, and business associate agreements are tracked, and each is mapped to a control. | Compliance Manager | Quarterly | Commitment register | CC2.3 | Operating |

### AI

| ID | Control | Owner | Frequency | Evidence | SOC 2 criteria | Status |
|---|---|---|---|---|---|---|
| AI-01 | Model providers are reviewed as subprocessors, their agreements bar training on customer data, and their retention settings are evidenced. | Compliance Manager | Per vendor and quarterly | Provider agreements; retention configuration export | CC9.2, C1.1 | Operating |
| AI-02 | Customer conversations are not used to train or fine-tune shared models without the customer's written opt-in, and the training pipeline reads only from a list of opted-in customers. | Machine Learning Engineer | Continuous | Opt-in list; pipeline configuration; opt-in records | C1.1, CC2.3 | Operating |
| AI-03 | Prompts and responses are redacted for sensitive data before logging, logs are kept for 30 days, and access to them follows AC-05. | Machine Learning Engineer | Continuous | Redaction test results; retention configuration | C1.1, C1.2, CC7.2 | In progress |
| AI-04 | A model, prompt, or tool change ships only after the evaluation suite passes, including tests for data leaking between customers and for unsafe actions. | Chief Technology Officer | Per change | Evaluation results attached to the release | CC8.1 | Operating |
| AI-05 | Actions the AI agent can take in a customer's systems are limited by per-customer permissions and dollar limits, high-risk actions need human approval, and every action is logged. | Product Manager | Continuous | Permission configuration; sample of the action log | CC6.1, CC6.3, CC7.2 | Operating |
| AI-06 | Staff review of customer conversations for quality is limited to trained reviewers and excludes customers flagged for protected health information unless the business associate agreement permits it. Checked by `access_review.py`. | Head of Support | Monthly | Reviewer list; sampling log | C1.1, CC6.3 | Operating |


## One set of controls, three frameworks

Buyers ask about SOC 2, ISO 27001, and HIPAA. They overlap heavily, so I build one set of controls and map it three ways. A company that passes its SOC 2 audit this way has already done much of the work for the other two.

- **SOC 2** criteria are from the [Trust Services Criteria][tsc].
- **ISO/IEC 27001** references are to [the 2022 edition][iso27001] and its Annex A, which lists [93 controls in four groups][annexa]. Two rows cite the standard's main clauses on risk assessment and management review.
- **HIPAA** references are to the [Security Rule][hipaa-c] at 45 CFR Part 164, Subpart C, and to the rule on [breach notice by a business associate][hipaa-410].

The mapping is my working crosswalk, not an official one. Each framework's auditor decides what satisfies it. "None direct" means the Security Rule has no provision aimed at that control, not that the control is unimportant.


| Control | SOC 2 | ISO/IEC 27001:2022 | HIPAA Security Rule |
|---|---|---|---|
| GV-01 | CC5.3, CC2.2 | A.5.1 | 164.308(a)(1)(i), 164.316(b)(1) |
| GV-02 | CC1.3 | A.5.2 | 164.308(a)(2) |
| GV-03 | CC3.1, CC3.2, CC3.3, CC3.4 | Clause 6.1.2 | 164.308(a)(1)(ii)(A), 164.308(a)(1)(ii)(B) |
| GV-04 | CC1.2, CC2.1, CC4.1, CC4.2, CC5.1 | Clause 9.3 | 164.308(a)(8) |
| GV-05 | CC1.1, CC1.5 | A.6.2 | 164.308(a)(1)(ii)(C) |
| HR-01 | CC1.4 | A.6.1 | 164.308(a)(3)(ii)(B) |
| HR-02 | CC1.4, CC2.2 | A.6.3 | 164.308(a)(5)(i) |
| HR-03 | CC6.2, CC6.3 | A.6.5, A.5.18 | 164.308(a)(3)(ii)(C) |
| AC-01 | CC6.1 | A.8.5, A.5.17 | 164.312(d), 164.312(a)(2)(i) |
| AC-02 | CC6.2, CC6.3 | A.5.15, A.5.18 | 164.308(a)(4)(ii)(B) |
| AC-03 | CC6.2, CC6.3, CC4.1 | A.5.18 | 164.308(a)(4)(ii)(C) |
| AC-04 | CC6.1, CC6.3 | A.8.2 | 164.308(a)(3)(i) |
| AC-05 | CC6.1, CC6.3, C1.1 | A.8.3 | 164.312(a)(1), 164.312(b) |
| AC-06 | CC6.1 | A.5.16, A.5.17 | 164.312(a)(1) |
| IN-01 | CC6.7, CC6.8 | A.8.1, A.8.7 | 164.308(a)(5)(ii)(B), 164.312(a)(2)(iii) |
| IN-02 | CC6.1, CC6.7 | A.8.24 | 164.312(a)(2)(iv), 164.312(e)(2)(ii) |
| IN-03 | CC6.6 | A.8.20 | 164.312(e)(1) |
| IN-04 | CC7.1 | A.8.8 | 164.308(a)(1)(ii)(B) |
| CH-01 | CC8.1, CC5.2 | A.8.32, A.8.25 | None direct |
| CH-02 | CC8.1, C1.1 | A.8.31, A.8.33 | None direct |
| CH-03 | CC8.1, CC7.1 | A.8.9 | None direct |
| OP-01 | CC7.2 | A.8.15, A.8.16 | 164.312(b), 164.308(a)(1)(ii)(D) |
| OP-02 | CC7.3, CC7.4, CC7.5 | A.5.24, A.5.26 | 164.308(a)(6)(ii) |
| OP-03 | A1.2, A1.3 | A.8.13 | 164.308(a)(7)(ii)(A), 164.308(a)(7)(ii)(D) |
| OP-04 | CC9.1, A1.3 | A.5.29, A.5.30 | 164.308(a)(7)(ii)(B), 164.308(a)(7)(ii)(C) |
| OP-05 | A1.1 | A.8.6 | None direct |
| VN-01 | CC9.2, CC6.4 | A.5.19, A.5.22 | 164.308(b)(1) |
| VN-02 | CC9.2, C1.1 | A.5.20 | 164.308(b)(3), 164.314(a)(2)(i)(C) |
| VN-03 | CC2.3, CC9.2 | A.5.21 | None direct |
| DT-01 | C1.1 | A.5.12, A.5.13 | None direct |
| DT-02 | C1.2, CC6.5 | A.8.10 | 164.310(d)(2)(i) |
| DT-03 | CC6.1, C1.1 | A.8.3 | 164.312(a)(1) |
| DT-04 | CC2.3 | A.5.31 | 164.314(a)(2)(i)(C), 164.410 |
| AI-01 | CC9.2, C1.1 | A.5.19, A.5.20, A.5.23 | 164.308(b)(2) |
| AI-02 | C1.1, CC2.3 | A.5.34 | None direct |
| AI-03 | C1.1, C1.2, CC7.2 | A.8.11, A.8.15 | 164.312(b) |
| AI-04 | CC8.1 | A.8.29, A.8.32 | None direct |
| AI-05 | CC6.1, CC6.3, CC7.2 | A.8.2, A.5.15 | None direct |
| AI-06 | C1.1, CC6.3 | A.5.15, A.6.3 | 164.308(a)(4)(ii)(B) |


## What the matrix checks for itself

Two things break a control matrix as it grows: a criterion nobody mapped, and a control with no evidence. A script checks both each quarter.

```text
2026-Q3: 31 of 32 operating controls have evidence; 0 criteria unmapped.
```

Every criterion in scope has at least one control. If a control were deleted and left a criterion uncovered, the script would name it and exit with an error, which fails the automated check in the repository.

[annexa]: https://www.isms.online/iso-27001/annex-a-2022/
[hipaa-410]: https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-C/part-164/subpart-D/section-164.410
[hipaa-c]: https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-C/part-164/subpart-C
[iso27001]: https://www.iso.org/standard/27001
[tsc]: https://www.aicpa-cima.com/resources/download/2017-trust-services-criteria-with-revised-points-of-focus-2022
