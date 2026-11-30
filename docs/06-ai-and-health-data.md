# AI and Health Data

SOC 2 was written before AI agents answered customers. Its criteria still apply, but an AI support company has risks an ordinary software company does not, and a few health care customers change its legal position. This document covers both.

## What is different about an AI support company

The [Trust Services Criteria][tsc] do not mention AI. That is workable, because the criteria ask about outcomes: who can reach the data, how changes are controlled, what vendors do with it. The AI-specific risks need AI-specific controls, mapped to the criteria that already exist.

Six things are different, and each has a control in the [matrix](02-control-matrix.md).

| What is different | The risk | Control |
|---|---|---|
| **Every conversation goes to a model provider** | A vendor holds the company's most sensitive data, and its default settings may keep it or learn from it | AI-01: providers are reviewed as vendors, the contract bars training on customer data, and the retention setting is exported as evidence |
| **Conversations are tempting training data** | One customer's messages improve a model that serves another, without permission | AI-02: no training on customer conversations without written opt-in, enforced by a list the pipeline reads |
| **Prompts and responses are logged for debugging** | Logs become a second, less protected copy of customer data | AI-03: redaction before logging, 30-day retention, access on request |
| **A prompt change is a production change** | Behavior changes with no code review and no test | AI-04: model, prompt, and tool changes ship only after an evaluation suite passes, including tests for data leaking between customers |
| **The agent acts, not only answers** | A refund or account change is made that nobody approved | AI-05: per-customer permissions and dollar limits, human approval for high-risk actions, every action logged |
| **People read conversations to check quality** | Staff see data they have no need to see | AI-06: trained reviewers only, and customers flagged for health information are excluded unless their agreement allows it |

## When a customer is a health care company

Three of Sedgewren's customers are health care companies. When a patient writes to one of them, the message may contain health information, and Sedgewren's position changes.

**Sedgewren becomes a business associate.** Under HIPAA, a business associate is a person who, on behalf of a covered entity, ["creates, receives, maintains, or transmits protected health information"][hipaa-103] for a regulated function. Answering a clinic's patients on the clinic's behalf fits.

**So do its vendors.** The definition includes ["A subcontractor that creates, receives, maintains, or transmits protected health information on behalf of the business associate."][hipaa-103] The model provider and the cloud host both handle those messages.

**Each link needs a written agreement.** A business associate may let a subcontractor handle the information ["only if the business associate obtains satisfactory assurances"][hipaa-308] that the subcontractor will safeguard it, documented in a written contract. If a model provider will not sign one, health care customers' messages cannot go to that provider. That is an engineering requirement, not only a contract term: the product has to route by customer.

**The Security Rule applies to Sedgewren directly.** Its administrative safeguards begin with the words ["A covered entity or business associate must"][hipaa-308]. The crosswalk in the [control matrix](02-control-matrix.md#one-set-of-controls-three-frameworks) shows which controls answer which provisions.

**Incidents must be reported upstream.** A business associate must report security incidents to the covered entity, [including breaches of unsecured protected health information][hipaa-314]. For a breach, the outer limit is ["without unreasonable delay and in no case later than 60 calendar days after discovery of a breach."][hipaa-410] Customers' agreements usually set a much shorter time, so the commitment register (DT-04) tracks the shortest promise made to anyone.

## What I would do in the first two weeks

1. **Find out who sends health information.** Ask the three health care customers what their patients write. Flag those customers in the product (DT-01).
2. **Read every agreement in the chain.** Confirm a business associate agreement with each of those customers, and with every vendor their data touches (VN-02, AI-01).
3. **Trace one message.** Follow one health care customer's conversation from the widget to the model, the logs, the support console, and the backups. Every stop is a place the safeguards have to hold.
4. **Close the support console.** Limit who can open those customers' conversations, and take them out of quality review unless the agreement allows it (AC-05, AI-06).
5. **Write down the reporting clock.** One page that says who is called, in what order, and by when, if those messages are exposed.

My medical training helps in one narrow and practical way here. I can read a support transcript and tell whether it contains health information, which is the first question and often the hardest to answer.

## A rule that is proposed, not final

In December 2024 the Department of Health and Human Services [proposed an update to the Security Rule][hipaa-nprm] that would require health plans, most health care providers, and their business associates to strengthen cybersecurity protections for health information. It is widely discussed as if it were in force. It is not. The federal regulatory agenda lists it as a [long-term action, with final action projected for July 2027][hipaa-agenda].

I build to the rule as it is, record the proposal in the risk register, and note where the controls already meet it. Multi-factor authentication, encryption, and an asset inventory are in this program because SOC 2 buyers expect them, whatever the final rule says.

## Standards buyers will ask about next

- **ISO/IEC 27001.** The [2022 edition][iso27001] sets requirements for an information security management system. Certification is separate from SOC 2 and is done by a certification body, not a CPA firm. The crosswalk shows how the same controls map to it.
- **ISO/IEC 42001.** Published in December 2023, [this standard][iso42001] sets requirements for establishing, maintaining, and improving an AI management system. Enterprise buyers have begun to ask AI vendors about it. The AI controls here are a start on it, not a substitute.

I would not chase either until a customer asks. I would keep the crosswalk current so that the answer, when they ask, is a date and not a project plan.

[hipaa-103]: https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-C/part-160/subpart-A/section-160.103
[hipaa-308]: https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-C/part-164/subpart-C/section-164.308
[hipaa-314]: https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-C/part-164/subpart-C/section-164.314
[hipaa-410]: https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-C/part-164/subpart-D/section-164.410
[hipaa-agenda]: https://www.reginfo.gov/public/do/eAgendaViewRule?pubId=202510&RIN=0945-AA22
[hipaa-nprm]: https://www.hhs.gov/hipaa/for-professionals/security/hipaa-security-rule-nprm/index.html
[iso27001]: https://www.iso.org/standard/27001
[iso42001]: https://www.iso.org/standard/42001
[tsc]: https://www.aicpa-cima.com/resources/download/2017-trust-services-criteria-with-revised-points-of-focus-2022
