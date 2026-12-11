# BlueMoon Chrome-to-Windows Exploit-Chain Research

**Candidate submission package — emergency research version**

## Scope
This repository is a defensive, non-weaponized research submission. It does not contain exploit code,
a sandbox escape, kernel privilege-escalation code, malware, persistence, credential theft, or payload execution.

## Contents
- `report.md` — research, security-boundary analysis, detection and mitigation plan.
- `diagrams/chain.mmd` — Mermaid chain diagram.
- `scripts/analyze_sysmon.py` — offline heuristic over exported Sysmon Event ID 1 JSONL.
- `evidence/sample_sysmon.jsonl` — explicitly synthetic test events.
- `tests/test_analyzer.py` — basic unit tests.

## Run the offline demonstration
Requires Python 3.9+; no third-party packages.

```bash
python scripts/analyze_sysmon.py evidence/sample_sysmon.jsonl
python -m unittest discover -s tests -v
```

The sample data is synthetic. The output demonstrates that the detection logic runs; it is **not** evidence
that any CVE was reproduced or that a real system was compromised.

## Evidence status
- Public vulnerability descriptions and patch references: cited in `report.md`.
- Offline detection script: included and can be run locally.
- Synthetic test data: included and clearly labelled.
- Live reproduction of the vulnerabilities: **not performed**.
- Windows host inventory / Sysmon export: **not collected in this package**.

## Review checklist
1. Replace candidate/institution details if required.
2. Run the script and unit tests on your machine.
3. If available, add your own redacted Sysmon export and Windows/browser version inventory.
4. Do not claim live exploit reproduction unless you have independently performed an authorized safe test.
