# User Access Review: 2026-Q3

- **Review date:** 2026-10-05
- **Prepared by:** Compliance Manager
- **Systems reviewed:** 4
- **Accounts reviewed:** 64
- **Exceptions found:** 12 (5 high, 5 medium, 2 low)
- **Accounts with no exception:** 52

## Systems

| System | Accounts | Privileged | Service accounts | Exceptions |
|---|---|---|---|---|
| Identity provider | 25 | 3 | 0 | 2 |
| Source control | 15 | 3 | 1 | 3 |
| Cloud platform | 14 | 11 | 4 | 5 |
| Support console | 10 | 3 | 0 | 2 |

- **Support console:** Sign-in is through the identity provider, so multi-factor authentication is checked there.

## Inputs

The roster lists 28 people, 3 of whom had left before the review date. Each input file is identified by its SHA-256 hash, so anyone can confirm later that the review ran on these exact exports.

| File | SHA-256 |
|---|---|
| hr_roster.csv | `0ac3f1a0b99829742bd8cfd232f01263c3598989255135bae96903dcbeea9a22` |
| role_matrix.csv | `1d9385a666cfd510b2ecade13e19e133c4db2ee8c056c423ad4166a7c47ccfc0` |
| idp_users.csv | `ee2494fe4bf7e69fa06d5b7826fc79728ad54668428c5c6438eae592e55288ed` |
| source_control_members.csv | `9359a49c5a9f6febf149c7f3cc500b6489d9608bd7d06c402f0c9bb58264e5b9` |
| cloud_iam_users.csv | `eac1f56a9e01125821ca36906a9ce2e000c5e3ce7c55c36b287a0cc1cb0b4ea4` |
| support_console_users.csv | `c488223ec86d6f16373946ae260f20a181377abc9df908cd8092edbfc395c628` |

## Rules applied

Dormancy window: 90 days.

| Rule | What it checks | Severity | Control |
|---|---|---|---|
| TERMINATED_ACTIVE | An account is still active for a person whose employment or contract has ended. | High | HR-03 |
| NO_ROSTER_MATCH | A human account does not match anyone on the HR roster. | High | AC-02 |
| ADMIN_NO_MFA | A privileged human account has no multi-factor authentication. | High | AC-01 |
| NO_MFA | A human account has no multi-factor authentication. | Medium | AC-01 |
| PRIVILEGE_OUTSIDE_ROLE | A privileged role is held by someone whose department is not approved for it. | Medium | AC-04 |
| SERVICE_ACCOUNT_OWNER | A service account has no owner, or its owner has left. | Medium | AC-06 |
| DORMANT | An account has had no activity within the dormancy window. | Low | AC-03 |

## Exceptions

| ID | Severity | System | Account | Person | Detail | Recommended action |
|---|---|---|---|---|---|---|
| AR-2026Q3-001 | High | Cloud platform | daniel.reyes | Daniel Reyes | Role: Admin. | Enroll in multi-factor authentication or remove the privilege. |
| AR-2026Q3-002 | High | Cloud platform | jonas.keller | Jonas Keller | Employee ended 2026-08-14; account still active 52 days later. Role: PowerUser. | Remove the account and review its activity since the end date. |
| AR-2026Q3-003 | High | Source control | jkeller | Jonas Keller | Employee ended 2026-08-14; account still active 52 days later. Role: member. | Remove the account and review its activity since the end date. |
| AR-2026Q3-004 | High | Source control | twieczorek-dev | Unknown | tomasz.w.dev@mailbox.example is not on the roster. | Identify the owner or remove the account. |
| AR-2026Q3-005 | High | Support console | nikhil.varma@sedgewren.example | Nikhil Varma | Contractor ended 2026-07-31; account still active 66 days later. Role: agent. | Remove the account and review its activity since the end date. |
| AR-2026Q3-006 | Medium | Cloud platform | svc-export-legacy | Jonas Keller | Owner left on 2026-08-14. | Assign a current owner and rotate the credential. |
| AR-2026Q3-007 | Medium | Cloud platform | svc-metrics | Unknown | No owner is recorded. | Assign a current owner and rotate the credential. |
| AR-2026Q3-008 | Medium | Identity provider | chloe.marchetti | Chloe Marchetti | Role: user. | Enroll in multi-factor authentication. |
| AR-2026Q3-009 | Medium | Identity provider | peter.okonkwo | Peter Okonkwo | People holds admin; approved: Engineering, Security. | Remove the privilege, or approve it and update the role matrix. |
| AR-2026Q3-010 | Medium | Support console | samir.qureshi@sedgewren.example | Samir Qureshi | Sales holds admin; approved: Security, Support. | Remove the privilege, or approve it and update the role matrix. |
| AR-2026Q3-011 | Low | Cloud platform | yuki.tanabe | Yuki Tanabe | Last activity 2026-04-18, more than 90 days ago. | Confirm the need with the manager or remove the account. |
| AR-2026Q3-012 | Low | Source control | obrandt | Olivia Brandt | Last activity 2026-05-02, more than 90 days ago. | Confirm the need with the manager or remove the account. |

## Reviewer decisions

The reviewer records one decision for each exception in `decisions.csv`: Remove, Change, or Keep with a written reason. Each Remove or Change carries a ticket and a due date. `followup.py` then checks a later export to confirm the change was made.

| Reviewed by | Role | Date | Signature |
|---|---|---|---|
|  |  |  |  |
