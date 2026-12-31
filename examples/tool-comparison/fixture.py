"""Writes the sample project. Every tool sees the same spec text, code and tests."""
import os
REQS = [
 ("REQ-LIMIT-001","Transfer limit","The system MUST reject a transfer above 1000 EUR.","a transfer of 1001 EUR","it is rejected","src/transfers.py","tests/test_transfers.py"),
 ("REQ-BALANCE-002","Balance check","The system MUST reject a transfer larger than the account balance.","a balance of 50 EUR and a transfer of 60 EUR","it is rejected","src/transfers.py","tests/test_transfers.py"),
 ("REQ-FEE-003","Transfer fee","The fee MUST be 1 percent of the amount, and at least 1 EUR.","a transfer of 200 EUR","the fee is 2 EUR","src/transfers.py","tests/test_transfers.py"),
 ("REQ-AUDIT-004","Audit entry","Each accepted transfer MUST add one audit entry with its id and amount.","an accepted transfer","one entry holds its id and amount","src/audit.py","tests/test_audit.py"),
 ("REQ-LOCK-005","Account lock","The account MUST lock after 3 wrong PIN entries in a row.","3 wrong PIN entries","the account is locked","src/auth.py","tests/test_auth.py"),
 ("REQ-EXPIRY-006","Session expiry","A session MUST expire 15 minutes after its last use.","a session last used 16 minutes ago","it is expired","src/auth.py","tests/test_auth.py"),
 ("REQ-REFUND-007","Refund window","A refund MUST be possible for up to 30 days after the transfer.","a transfer made 31 days ago","the refund is refused","src/refund.py","tests/test_refund.py"),
 ("REQ-IBAN-008","IBAN format","An IBAN MUST be stored without spaces and in upper case.","the IBAN ro49 aaaa 1b31","it is stored as RO49AAAA1B31","src/iban.py","tests/test_iban.py"),
]
F = {}
F["src/__init__.py"] = ""
F["src/transfers.py"] = '''"""Rules a transfer must pass."""


# implements: REQ-LIMIT-001
def within_limit(amount):
    return amount <= 1000


# implements: REQ-BALANCE-002
def covered(balance, amount):
    return amount <= balance


# implements: REQ-FEE-003
def fee(amount):
    return max(1, amount * 0.01)
'''
F["src/audit.py"] = '''"""The audit trail."""


# implements: REQ-AUDIT-004
def record(log, transfer_id, amount):
    log.append({"id": transfer_id, "amount": amount})
    return log
'''
F["src/auth.py"] = '''"""PIN entry and sessions."""


# implements: REQ-LOCK-005
def after_wrong_pin(account):
    account["wrong"] += 1
    if account["wrong"] >= 3:
        account["locked"] = True
    return account


# implements: REQ-EXPIRY-006
def expired(last_used, now):
    return now - last_used > 15 * 60
'''
F["src/refund.py"] = '''"""Refunds."""


# implements: REQ-REFUND-007
def refundable(days_since_transfer):
    return days_since_transfer <= 30
'''
F["src/iban.py"] = '''"""IBAN storage."""


# implements: REQ-IBAN-008
def normalise(iban):
    return iban.replace(" ", "").upper()
'''
def t(rid, name, body):
    return "# tested-by: {0}\n# verifies: {0}#CASE-1\ndef {1}():\n{2}".format(rid, name, body)
F["tests/__init__.py"] = ""
F["tests/test_transfers.py"] = "from src.transfers import covered, fee, within_limit\n\n\n" + "\n\n".join([
 t("REQ-LIMIT-001","test_limit","    assert not within_limit(1001)\n    assert within_limit(1000)\n"),
 t("REQ-BALANCE-002","test_balance","    assert not covered(50, 60)\n"),
 t("REQ-FEE-003","test_fee","    assert fee(200) == 2\n")])
F["tests/test_audit.py"] = "from src.audit import record\n\n\n" + t("REQ-AUDIT-004","test_audit","    assert record([], 7, 20) == [{\"id\": 7, \"amount\": 20}]\n")
F["tests/test_auth.py"] = "from src.auth import after_wrong_pin, expired\n\n\n" + "\n\n".join([
 t("REQ-LOCK-005","test_lock","    account = {\"wrong\": 0, \"locked\": False}\n    for _ in range(3):\n        after_wrong_pin(account)\n    assert account[\"locked\"]\n"),
 t("REQ-EXPIRY-006","test_expiry","    assert expired(0, 16 * 60)\n")])
F["tests/test_refund.py"] = "from src.refund import refundable\n\n\n" + t("REQ-REFUND-007","test_refund","    assert not refundable(31)\n")
F["tests/test_iban.py"] = "from src.iban import normalise\n\n\n" + t("REQ-IBAN-008","test_iban","    assert normalise(\"ro49 aaaa 1b31\") == \"RO49AAAA1B31\"\n")
SPEC = '''# Feature Specification: Transfers

**Feature Branch**: `001-transfers`

**Created**: 2026-12-31

**Status**: Draft

**Input**: User description: "Transfers between accounts, with limits and an audit trail."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Send a transfer (Priority: P1)

A customer sends money and sees at once whether it was accepted.

**Why this priority**: Without it there is no product.

**Independent Test**: Send one transfer inside the limit and one above it.

**Acceptance Scenarios**:

1. **Given** a covered transfer, **When** it is sent, **Then** it is accepted.

### User Story 2 - Get a refund (Priority: P2)

A customer takes back a recent transfer.

**Why this priority**: It lowers support work.

**Independent Test**: Refund a transfer made today.

**Acceptance Scenarios**:

1. **Given** a transfer made today, **When** a refund is asked for, **Then** it is granted.

## Requirements *(mandatory)*

### Functional Requirements

''' + "".join("- **{}**: {}\n".format(r[0], r[2]) for r in REQS) + '''
## Assumptions

- Amounts are in EUR.
'''
F["specs/001-transfers/spec.md"] = SPEC
F[".specify/spec.md"] = SPEC
F["specs/001-transfers/plan.md"] = '''# Implementation Plan: Transfers

**Spec**: [spec.md](spec.md)

## Summary

Plain functions in one package. The assumptions are in `specs/001-transfers/spec.md §Assumptions`.

## Commands

```bash
bash scripts/run-tests.sh
```
'''
F["specs/001-transfers/tasks.md"] = '''# Tasks: Transfers

**Prerequisites**: [plan.md](plan.md), [spec.md](spec.md)

## Phase 1: User Story 1 - Send a transfer (Priority: P1)

- [X] T001 [US1] Write the transfer rules in src/transfers.py
- [X] T002 [US1] Write the audit trail in src/audit.py
- [X] T003 [US1] Write PIN entry and sessions in src/auth.py
- [X] T004 [US1] Store the IBAN in src/iban.py

## Phase 2: User Story 2 - Get a refund (Priority: P2)

- [X] T005 [US2] Write the refund window in src/refund.py
'''
F["scripts/run-tests.sh"] = "#!/usr/bin/env bash\nset -euo pipefail\npython3 -m pytest -q tests\n"
F["README.md"] = "# Transfers\n\nA small sample. The spec is [here](specs/001-transfers/spec.md).\n"
for rid, title, clause, when, then, _s, _t in REQS:
    F["requirements/%s.md" % rid] = '''---
id: {}
status: confirmed
layer: feature
owner: sample
---

# {}

## Description
> {} keeps customers and the bank safe from mistakes.

- {}

## Cases
CASE-1
  Given  {}
  When   the rule is applied
  Then   {}
'''.format(rid, title, title, clause, when, then)
def write(root):
    for p, s in F.items():
        q = os.path.join(root, p); os.makedirs(os.path.dirname(q), exist_ok=True)
        open(q, "w", encoding="utf-8", newline="\n").write(s)
