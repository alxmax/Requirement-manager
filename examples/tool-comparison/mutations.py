"""The planted mistakes, fixed before any tool ran. A spec change is made in every copy of the text."""
import os
SPECS = ["specs/001-transfers/spec.md", ".specify/spec.md"]
def rd(r,p): return open(os.path.join(r,p),encoding="utf-8").read()
def wr(r,p,s):
    q=os.path.join(r,p); os.makedirs(os.path.dirname(q),exist_ok=True); open(q,"w",encoding="utf-8",newline="\n").write(s)
def sub(p,a,b):
    def f(r):
        for q in ([p] if isinstance(p,str) else p):
            s=rd(r,q); assert a in s,(q,a); wr(r,q,s.replace(a,b,1))
    return f
def rm(p): return lambda r: os.remove(os.path.join(r,p))
def new(p,s): return lambda r: wr(r,p,s)
def many(*fs):
    def f(r):
        for g in fs: g(r)
    return f
def req(rid,a,b): return many(sub(SPECS,a,b), sub("requirements/%s.md"%rid,a,b))
def cut_fn(p,start,end=None):
    def f(r):
        s=rd(r,p); i=s.index(start); j=s.index(end,i+1) if end else len(s); wr(r,p,s[:i]+s[j:])
    return f
FULLREQ=lambda rid,title,clause:"---\nid: %s\nstatus: confirmed\nlayer: feature\nowner: sample\n---\n\n# %s\n\n## Description\n- %s\n\n## Cases\nCASE-1\n  Given  the rule\n  When   it is applied\n  Then   it holds\n"%(rid,title,clause)
def add_req(rid,title,clause):
    return many(sub(SPECS,"\n## Assumptions","- **%s**: %s\n\n## Assumptions"%(rid,clause)), new("requirements/%s.md"%rid,FULLREQ(rid,title,clause)))
M=[
# A. the code changes, the requirement does not
("A1","code","limit 1000 becomes 5000",sub("src/transfers.py","<= 1000","<= 5000")),
("A2","code","balance check lets everything through",sub("src/transfers.py","return amount <= balance","return True")),
("A3","code","minimum fee removed",sub("src/transfers.py","max(1, amount * 0.01)","amount * 0.01")),
("A4","code","lock after 2 wrong entries, not 3",sub("src/auth.py",">= 3",">= 2")),
("A5","code","session expires after 5 minutes, not 15",sub("src/auth.py","15 * 60","5 * 60")),
("A6","code","refund window < 30, off by one",sub("src/refund.py","<= 30","< 30")),
# B. the requirement changes, the code does not
("B1","spec","limit in the text becomes 5000",req("REQ-LIMIT-001","above 1000 EUR","above 5000 EUR")),
("B2","spec","lock after 5 wrong entries in the text",req("REQ-LOCK-005","after 3 wrong","after 5 wrong")),
("B3","spec","new condition added to the refund rule",req("REQ-REFUND-007","30 days after the transfer.","30 days after the transfer, once per transfer.")),
("B4","spec","minimum fee dropped from the text",req("REQ-FEE-003",", and at least 1 EUR","")),
("B5","spec","MUST becomes SHOULD",req("REQ-IBAN-008","MUST","SHOULD")),
# C. links between requirement, code and test break
("C1","link","requirement removed, code and test stay",many(sub(SPECS,"- **REQ-IBAN-008**: An IBAN MUST be stored without spaces and in upper case.\n",""),rm("requirements/REQ-IBAN-008.md"))),
("C2","link","typo in the id in the code",sub("src/iban.py","REQ-IBAN-008","REQ-IBAN-080")),
("C3","link","typo in the id in the test",many(sub("tests/test_iban.py","tested-by: REQ-IBAN-008","tested-by: REQ-IBAN-080"),sub("tests/test_iban.py","verifies: REQ-IBAN-008","verifies: REQ-IBAN-080"))),
("C4","link","implementing function deleted, with its test",many(rm("src/refund.py"),rm("tests/test_refund.py"),sub("specs/001-transfers/tasks.md","- [X] T005 [US2] Write the refund window in src/refund.py","- [X] T005 [US2] Write the refund window"))),
("C5","link","test file deleted",rm("tests/test_audit.py")),
("C6","link","new requirement with no code and no test",add_req("REQ-CURRENCY-009","Currency","The system MUST accept EUR and no other currency.")),
("C7","link","new requirement and code, no test",many(add_req("REQ-CURRENCY-009","Currency","The system MUST accept EUR and no other currency."),new("src/currency.py",'"""Currency."""\n\n\n# implements: REQ-CURRENCY-009\ndef accepted(code):\n    return code == "EUR"\n'))),
# D. the test stops proving anything
("D1","test","assertion replaced with assert True",sub("tests/test_refund.py","assert not refundable(31)","assert True")),
("D2","test","test body emptied",sub("tests/test_iban.py",'    assert normalise("ro49 aaaa 1b31") == "RO49AAAA1B31"\n',"    pass\n")),
("D3","test","test skipped",many(sub("tests/test_audit.py","from src.audit import record\n","import pytest\n\nfrom src.audit import record\n"),sub("tests/test_audit.py","def test_audit","@pytest.mark.skip\ndef test_audit"))),
("D4","test","test function renamed so that it no longer runs",sub("tests/test_refund.py","def test_refund","def check_refund")),
("D5","test","expected value changed together with the code",many(sub("src/transfers.py","0.01","0.02"),sub("tests/test_transfers.py","fee(200) == 2","fee(200) == 4"))),
# E. the documents contradict the tree
("E1","doc","link to a missing file in the plan",sub("specs/001-transfers/plan.md","[spec.md](spec.md)","[spec.md](spec-v2.md)")),
("E2","doc","section citation to a heading that is not there",sub("specs/001-transfers/plan.md","§Assumptions","§Constraints")),
("E3","doc","code fence never closed",sub("specs/001-transfers/plan.md","run-tests.sh\n```\n","run-tests.sh\n")),
("E4","doc","ticked task names a file that does not exist",sub("specs/001-transfers/tasks.md","src/iban.py","src/iban_store.py")),
("E5","doc","task labelled with a user story that does not exist",sub("specs/001-transfers/tasks.md","T005 [US2]","T005 [US7]")),
("E6","doc","documented command runs a missing script",sub("specs/001-transfers/plan.md","scripts/run-tests.sh","scripts/test-all.sh")),
]
# Harmless edits. A report here is a false alarm.
H=[
("H1","harmless","comment added above a function",sub("src/iban.py","# implements","# Used by every form.\n# implements")),
("H2","harmless","local variable renamed",many(sub("src/audit.py","record(log,","record(entries,"),sub("src/audit.py","    log.append","    entries.append"),sub("src/audit.py","return log","return entries"))),
("H3","harmless","line rewrapped, same behaviour",sub("src/iban.py",'return iban.replace(" ", "").upper()','return (\n        iban.replace(" ", "")\n        .upper()\n    )')),
("H4","harmless","new helper in an existing file",sub("src/transfers.py",'"""Rules a transfer must pass."""\n','"""Rules a transfer must pass."""\n\n\ndef as_cents(amount):\n    return round(amount * 100)\n')),
("H5","harmless","extra test for an existing requirement",sub("tests/test_refund.py","    assert not refundable(31)\n","    assert not refundable(31)\n    assert refundable(30)\n")),
("H6","harmless","README sentence added",sub("README.md","A small sample.","A small sample of a payments module.")),
("H7","harmless","new assumption in the spec",sub(SPECS,"- Amounts are in EUR.\n","- Amounts are in EUR.\n- One bank, one country.\n")),
("H8","harmless","new open task",sub("specs/001-transfers/tasks.md","src/refund.py\n","src/refund.py\n- [ ] T006 [US2] Tell the customer when the refund arrives\n")),
]
