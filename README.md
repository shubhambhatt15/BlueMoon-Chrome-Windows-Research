# BlueMoon Chrome-to-Windows Exploit-Chain Research

## Project Overview

This project focuses on studying the BlueMoon Chrome-to-Windows exploit chain from a cybersecurity perspective. The main aim is to understand how vulnerabilities in a web browser and Windows operating system can affect system security.

The research covers the vulnerabilities involved, the security boundaries between browser components and Windows, and possible ways to detect and prevent suspicious activity.

This project focuses on defensive analysis and safe testing. It does not include working exploit code or attempts to compromise a real system.

## Project Contents

The repository contains the following files:

- `report.md` – Research on the vulnerabilities, security boundaries, detection methods, and mitigation techniques.
- `diagrams/chain.mmd` – Diagram showing the stages of the exploit chain.
- `scripts/analyze_sysmon.py` – Python script used to analyse Sysmon process creation logs.
- `evidence/sample_sysmon.jsonl` – Sample Sysmon events created for testing.
- `tests/test_analyzer.py` – Unit tests for checking the detection script.
- `evidence/validation_results.txt` – Results from running the script and tests.

## Technologies Used

- Python
- Windows Sysmon logs
- JSONL
- Git and GitHub
- Mermaid diagrams

## Running the Project

Python 3.9 or later is required. No additional Python packages are needed.

**Step 1: Run the detection script**

```bash
python scripts/analyze_sysmon.py evidence/sample_sysmon.jsonl
```

**Step 2: Run the unit tests**

```bash
python -m unittest discover -s tests -v
```

The script checks process creation events and identifies certain suspicious parent-child process relationships, such as a browser launching a command shell or scripting utility.

## Testing and Evidence

The detection script was tested using sample Sysmon events. The unit tests were also executed to check the basic functionality of the detection logic.

The sample events are synthetic and were created for demonstration purposes. They do not represent an actual attack or a compromised Windows machine.

## Limitations

- The actual vulnerabilities were not reproduced.
- No live Chrome sandbox escape or Windows privilege escalation was attempted.
- No real Windows Sysmon logs were collected for this submission.
- The detection script uses basic rules and may generate false positives.
- The script is intended as a basic demonstration, not a complete security monitoring solution.

## Conclusion

Through this research, I studied how browser vulnerabilities can potentially affect the security of the underlying operating system. I also explored the role of browser sandboxing, Windows security boundaries, and endpoint monitoring.

The practical part helped me understand how Sysmon process creation logs can be analysed using Python to identify potentially suspicious activity.

## References

The vulnerability research and technical background are documented in `report.md`, along with the references used during the research.
