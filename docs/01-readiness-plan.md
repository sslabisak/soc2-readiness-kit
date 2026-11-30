# Readiness Plan

Ninety days from kickoff to ready for the auditor. This is the plan I would bring on day one, shown on day 78: what is in scope, who owns what, what is done, and the three decisions that belong to leadership.

## The company

Sedgewren is invented for this sample. It is built to look like a typical AI support company: software that answers customer conversations and carries out support work.

| About | Detail |
|---|---|
| **Product** | An AI agent that answers customers by chat and email for other businesses, and takes actions for them: refunds, order changes, appointment changes. |
| **People** | 25 people, remote, no office. A Head of Security and one security engineer. No compliance lead until now. |
| **Customers** | About 140 businesses in retail, travel, and consumer services. Three are health care companies, and their customers' messages sometimes contain health information. |
| **Systems** | One cloud platform, an identity provider with single sign-on, source control, and an internal support console where staff can read customer conversations. Two outside model providers. |
| **Why now** | Two enterprise deals are waiting on a SOC 2 Type 2 report. The health care customers want assurances under HIPAA. A European prospect has asked about ISO/IEC 27001. |

**Kickoff:** Monday, August 3, 2026. **Shown as of:** Monday, October 19, 2026, day 78.

## What a SOC 2 report is, and whose job each part is

A SOC 2 report is an independent CPA firm's report on a company's controls. The AICPA describes SOC as ["a suite of service offerings CPAs may provide"][aicpa-soc2], and the controls are measured against its [Trust Services Criteria][tsc].

That splits the work in two. The audit firm examines and gives the opinion. The company does everything the firm examines: it sets the scope, builds the controls, runs them, keeps the evidence, and answers the auditor's requests. That second half is readiness, and it is the work on this site.

## Scope

Scope is the first decision because every later cost follows from it.

- **Security: in.** Security is the set of common criteria, CC1 through CC9. Every control here maps to at least one.
- **Availability: in.** Customers put Sedgewren in front of their own customers, so uptime is a contract term.
- **Confidentiality: in.** Customer conversations are the most sensitive thing the company holds.
- **Processing integrity and privacy: not in the first report.** No customer has asked for them. Adding them later is easier than carrying them unfinished into a first audit. I would revisit both at the first renewal.

That is 38 criteria in scope. The [control matrix](02-control-matrix.md) maps each one to at least one control, and a script fails if any is left unmapped.

**Systems in scope:** the production application, the model gateway, the support console, the identity provider, source control, and the cloud platform. **Out:** the marketing website and the finance tools, which hold no customer conversations.

**Vendors the system depends on:** the cloud host and the two model providers. Sedgewren does not control their data centers or their models, so it reviews their own audit reports each year and holds them to contract terms. See VN-01 and AI-01.

## The 90 days

### Days 1 to 15: Scope and gaps

- Walk each system with the engineer who runs it. Draw how a customer conversation moves from the customer's widget to the model and back, and where it is stored.
- List every system, every vendor that touches customer data, and every promise already made to customers in contracts and on the security page.
- Compare what exists against each criterion in scope. Each gap becomes one line: the control needed, its owner, the evidence that will prove it, and a date.
- Interview two or three audit firms and choose one.

**Leadership receives:** a two-page scope memo, the gap list, and the first version of the control matrix.

### Days 16 to 45: Build the controls

- Write the policies people will follow, and keep them short. A policy nobody reads is a finding waiting to happen.
- With engineering: require single sign-on and multi-factor authentication everywhere, protect the main branch, send security logs to one place, test a restore, and scan for vulnerabilities on a schedule.
- With People Operations: one checklist for joining and one for leaving, covering every system, including the ones outside single sign-on.
- Review the vendors that touch customer data, and sign what is missing.
- Run the first risk assessment and one incident exercise.

**Leadership receives:** approved policies, a risk register, and a weekly one-page status.

### Days 46 to 75: Run every control once, and automate the evidence

- Run each control and keep what it produces. A control that has never run cannot be shown to an auditor.
- Automate the repeat work first. The [access review](03-access-review.md) and the [evidence log](04-evidence.md) are the two that pay back fastest.
- Test each control the way an auditor will: ask for the evidence cold and see whether it stands on its own.

**Leadership receives:** the first quarterly scorecard and a list of every exception with its fix.

### Days 76 to 90: Readiness review and handoff

- Work the audit firm's request list early, as a rehearsal. See [Working with the auditor](05-working-with-the-auditor.md).
- Close or schedule every open exception.
- Draft the description of the system that goes in the report.
- Agree with the firm on the report type and dates.

**Leadership receives:** a go or no-go memo with the open items named.

## Who owns what

I do not own every control. I own the system that shows whether each control ran.

| Role | Owns |
|---|---|
| **Compliance Manager** | Scope, the control matrix, the evidence log, the scorecard, vendor reviews, customer commitments, and the audit firm relationship |
| **Head of Security** | Access rules, the quarterly access review decisions, risk assessment, incident response |
| **Engineering** | Change management, infrastructure, backups, logging, customer isolation, and the AI controls |
| **People Operations** | Background checks, training, joining and leaving |
| **Chief Executive Officer** | Policy approval, risk acceptance, and the three decisions below |
| **The audit firm** | The examination and the opinion. Nothing else. |

## Where it stands on day 78

- **39 controls:** 32 operating, 6 in progress, 1 planned.
- **Evidence:** 31 of 32 operating controls have evidence on file for the third quarter. The missing one is the vendor review record, VN-01.
- **First access review:** 64 accounts across four systems, 12 exceptions, 10 closed, one accepted with a written reason, one overdue.
- **Still being built:** removal of access in systems outside single sign-on (HR-03), ticketed access to production conversations (AC-05), service account ownership (AC-06), the penetration test (IN-04), deletion on schedule (DT-02), and redaction of logs (AI-03).

## Decisions for leadership

### Decision 1: A Type 1 report first, or straight to Type 2?

**For:** Chief Executive Officer. **Needed by:** day 80, before the audit firm sets its dates.

**The question.** A Type 1 report covers whether controls are suitably designed as of one date. A Type 2 report covers whether they also operated effectively over a period. One audit firm describes the Type 1 as something clients often accept ["as a bridge"][linford] while the Type 2 is on the way.

**Options.**

1. *Type 1 now, then Type 2.* Sales has a report in weeks. Costs a second engagement.
2. *Straight to Type 2.* One engagement. Sales has nothing to hand over until the period ends and the firm finishes its work.

**Recommendation.** Option 1. Two deals are waiting, and a Type 1 with a stated Type 2 window is something a buyer's security team can accept today. The work is not wasted: the Type 2 period starts the day the Type 1 is dated.

### Decision 2: How long is the first Type 2 period?

**For:** Chief Executive Officer, with Sales. **Needed by:** day 80.

**The question.** Audit firms describe the period as typically [3 to 12 months][bmss], and one notes that first-year reports [often cover six][linford]. A shorter period reaches sales sooner. A longer one answers more buyers.

**Options.**

1. *Three months.* Fastest. Some enterprise buyers will ask for a longer period next time.
2. *Six months.* What most buyers expect from a first report.

**Recommendation.** Ask the two waiting buyers which they will accept before choosing. If either needs six, choose six, because a report a buyer will not accept has no value.

### Decision 3: May engineers keep standing access to customer conversations?

**For:** Chief Technology Officer. **Needed by:** day 85.

**The question.** Four engineers can read production conversations at any time. It makes debugging fast. It also means the most sensitive data the company holds is open to people who need it a few times a month, and three customers send health information.

**Options.**

1. *Keep standing access.* No change to how engineers work. Hard to defend to a health care customer.
2. *Access on request.* An engineer opens a ticket, access lasts a set number of hours, and every grant is logged. This is control AC-05.

**Recommendation.** Option 2, with a two-minute path for incidents so that nobody is slowed down when production is failing. The log of grants then becomes evidence that collects itself.

[aicpa-soc2]: https://www.aicpa-cima.com/topic/audit-assurance/audit-and-assurance-greater-than-soc-2
[bmss]: https://www.bmss.com/soc-type-i-vs-type-ii-what-is-the-difference-and-which-do-you-need/
[linford]: https://linfordco.com/blog/what-is-soc-2/
[tsc]: https://www.aicpa-cima.com/resources/download/2017-trust-services-criteria-with-revised-points-of-focus-2022
