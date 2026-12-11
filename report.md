# BlueMoon Chrome-to-Windows Exploit-Chain Research

**Assessment:** Defensive vulnerability research and detection engineering  
**Environment:** Authorized, isolated lab only  
**Research date:** 11 December 2026  
**Evidence convention:** Publicly documented / independently tested / inference

## Executive summary

The assignment describes a browser-to-Windows exploit chain involving Chromium's V8 engine and a Windows local
privilege-escalation flaw. The security significance is the crossing of multiple trust boundaries: untrusted web
content is processed by a browser renderer; browser engine isolation and renderer sandboxing constrain impact;
a separate Windows kernel vulnerability may allow local privilege elevation if its prerequisites are met.

This submission focuses on defensive understanding, patch validation, telemetry and offline detection. It does not
attempt a live sandbox escape, kernel exploitation, payload execution or a full exploit chain.

**Important terminology clarification:** the assignment labels CVE-2026-87491 as a V8 sandbox escape. Public
vulnerability descriptions surfaced for this identifier describe an *out-of-bounds write in V8* that could allow
arbitrary code execution *inside Chrome's sandbox*. That wording alone does not establish an escape from the V8
sandbox. This report therefore preserves the assignment's chain as a research hypothesis while distinguishing
the public CVE description from the broader chain narrative.

## 1. Vulnerability research

### 1.1 CVE-2026-85046 — V8 type confusion

- **Component:** V8, the JavaScript engine used by Chromium-based browsers.
- **Public description:** type confusion in V8 in Google Chrome before 152.0.7977.82; a crafted HTML page could
  cause remote code execution within the browser sandbox.
- **Root-cause class:** type confusion (CWE-843). In general, this class occurs when a program treats a value or
  object as an incompatible type, potentially causing incorrect memory interpretation or unsafe operations.
- **Security implication:** successful exploitation may compromise the renderer's execution context, but the
  browser sandbox remains a separate security boundary.
- **Patch guidance:** use a vendor-fixed Chrome/Chromium build; verify the exact channel and platform release
  against Google's advisory because version numbers and backports vary.

**Confidence:** High for the public CVE description and affected-before version; detailed internal root cause
requires the upstream issue/patch diff and is not independently reverse-engineered here.

### 1.2 CVE-2026-87491 — V8 out-of-bounds write

- **Component:** V8 in Google Chrome.
- **Public description:** out-of-bounds write in V8 in Chrome before 153.0.8010.36; crafted HTML could allow
  arbitrary code execution inside the Chrome sandbox.
- **Root-cause class:** out-of-bounds write (CWE-787), based on public vulnerability records.
- **Security implication:** memory corruption in the renderer/V8 process can undermine assumptions about safe
  processing of untrusted content. The public description says execution inside the Chrome sandbox; it does not,
  by itself, prove a separate escape from that sandbox.
- **Patch guidance:** update to a vendor-fixed browser release and validate the installed version against the
  relevant platform advisory.

**Confidence:** High for the public description and fixed-before version; exact exploit mechanics and any role in
a wider campaign are not independently reproduced in this submission.

### 1.3 CVE-2026-85880 — Windows ALPC local privilege escalation

- **Component:** Windows Advanced Local Procedure Call (ALPC) subsystem.
- **Public description:** heap-based buffer overflow in Windows ALPC that may allow an authorized local attacker
  to elevate privileges.
- **Severity:** NVD lists Microsoft CNA CVSS 3.1 score 7.8 (High).
- **Prerequisite:** local access and authorization are indicated by the published vector; this is not described
  as a remote unauthenticated vulnerability.
- **Security implication:** a local privilege escalation can increase the impact after code execution has already
  occurred in a lower-privileged process.
- **Patch guidance:** install the applicable Microsoft security update for the exact Windows edition/build.
  Do not infer patch status from OS build alone; compare it with Microsoft's product-specific update guidance.

**Confidence:** High for the public description and CVSS vector; exploit-chain linkage is treated separately below.

## 2. Exploit-chain and security-boundary analysis

### 2.1 Conceptual stages

1. **Untrusted web content:** attacker-controlled page content reaches the browser after a user navigates to it.
2. **V8 memory-safety flaw:** a V8 defect may cause type confusion or memory corruption in the renderer.
3. **Renderer/browser boundary:** Chromium uses multiple processes. Renderer compromise does not automatically imply
   browser-process or operating-system compromise.
4. **Sandbox boundary:** renderer sandboxing, Site Isolation and brokered access are intended to restrict what a
   compromised renderer can access.
5. **Windows local privilege boundary:** a separate local kernel flaw may elevate privileges if the attacker has
   code execution in a suitable local context and all prerequisites are met.
6. **Defensive validation:** patch state, process telemetry, crash data and regression tests help defenders assess
   exposure without running an exploit.

### 2.2 Trust boundaries

| Boundary | Defensive purpose | Evidence/telemetry |
|---|---|---|
| Web origin → renderer | Treat remote content as untrusted | Browser version, URL/proxy logs, renderer crashes |
| Renderer → browser broker | Restrict privileged operations | Process tree, command line, sandbox/AppContainer state |
| Browser process → OS | Prevent arbitrary OS access | Process integrity, token, image/signature, access events |
| User process → Windows kernel | Enforce privilege separation | Windows build/patch state, Sysmon and security telemetry |

### 2.3 Documented facts versus inference

- **Documented:** CVE-2026-85046 is described publicly as V8 type confusion.
- **Documented:** CVE-2026-87491 is described publicly as a V8 out-of-bounds write; public descriptions state code execution inside Chrome's sandbox.
- **Documented:** CVE-2026-85880 is described as a Windows ALPC heap-based buffer overflow enabling local privilege escalation.
- **Inference requiring corroboration:** the exact operational sequence connecting all three vulnerabilities in a particular intrusion.
- **Not demonstrated here:** a live browser compromise, sandbox escape, kernel privilege escalation, or end-to-end chain.

### 2.4 Mitigations and boundaries

- **Site Isolation:** separates site content into renderer processes to reduce cross-site compromise impact.
- **Renderer sandbox:** limits renderer access to operating-system resources.
- **Broker model:** privileged operations are mediated by browser processes rather than freely available to renderers.
- **Windows security controls:** least privilege, current security updates, endpoint protection and application control reduce opportunity and impact.
- **Defense in depth:** no single mitigation should be assumed to stop every stage.

## 3. Safe reproduction and debugging methodology

A live exploit is not necessary or permitted for this defensive submission. A safe validation workflow is:

1. Record OS edition/build, browser product/version/channel and update status.
2. Export relevant Windows event telemetry from an authorized test host, removing usernames, paths and other sensitive data.
3. Use synthetic Sysmon Event ID 1 records to validate offline detection logic.
4. If vendor-provided regression tests or instructor fixtures are supplied, run only those in an isolated VM and record their documented expected result.
5. Compare patched and unpatched *version metadata* and vendor regression-test outcomes; do not execute exploit payloads.
6. Preserve command output, timestamps, tool versions and SHA-256 hashes of collected artifacts.

**Evidence in this package:** a Python offline analyzer, synthetic Sysmon-like JSONL records and unit tests. These prove only that the analysis logic executes against the included sample data. They do not reproduce any CVE.

## 4. Detection engineering

### 4.1 Useful telemetry

- Sysmon Event ID 1: process creation, parent process, image and command line.
- Sysmon Event ID 7 (if configured): image/module load telemetry; can be high volume.
- Sysmon Event ID 10 (if configured): process access telemetry; interpret cautiously.
- Windows Security process-creation auditing (where enabled).
- Browser version, executable path, digital signature and update channel.
- Windows OS build and installed security update inventory.
- EDR alerts, renderer crash diagnostics and browser child-process relationships.

### 4.2 Example detection hypothesis

A browser process spawning an unexpected command interpreter or scripting host is worth investigation, especially when
combined with unusual parent-child relationships, unsigned binaries, unexpected paths or suspicious network activity.
This is a heuristic, not a CVE signature. Browsers legitimately launch helpers and external applications, so allowlists
and analyst review are required.

The included `scripts/analyze_sysmon.py` implements a deliberately simple offline heuristic over exported JSONL.
It flags selected browser-to-shell child-process relationships and reports the source event. It does not claim to
detect the vulnerabilities themselves.

### 4.3 False-positive considerations

- Browser installers and update services can create child processes.
- Users may intentionally open downloaded files or external applications from a browser.
- Enterprise browser extensions and management tools may create unusual process trees.
- Command-line fields can be absent or truncated.
- Event collection configuration differs across endpoints.

Correlate multiple signals and review the signed image, path, user context, parent process and time window.

## 5. Mitigation and incident response

### Prevention
1. Apply Chrome/Chromium security updates through the organization's managed update process.
2. Apply Microsoft security updates appropriate to the exact Windows edition and build.
3. Remove local administrator rights where not required.
4. Keep renderer sandboxing and Site Isolation enabled; do not weaken browser security controls.
5. Use application control and endpoint protection, and restrict untrusted downloads.

### Validation
1. Collect browser and OS version inventory.
2. Compare versions with Google and Microsoft security advisories.
3. Confirm update installation and reboot requirements.
4. Re-run approved regression tests or vendor validation checks.
5. Confirm telemetry is arriving and alert logic produces expected results on synthetic fixtures.

### Incident response priorities
1. Isolate a suspected endpoint using the organization's approved EDR process.
2. Preserve browser, process, endpoint and relevant network telemetry.
3. Record process ancestry, image hashes, signatures, user context and patch state.
4. Hunt for related indicators across other endpoints.
5. Patch affected systems and verify remediation.
6. Document scope, timeline, confidence and remaining uncertainty.

## 6. Limitations

- No live exploitation or vulnerability trigger was attempted.
- No instructor-provided fixture was available in the supplied assignment file.
- Synthetic event data is used to test the analyzer.
- No actual Windows host inventory or Sysmon export is included.
- Exact exploit mechanics and the end-to-end campaign sequence are not independently confirmed here.
- Detection heuristics are not proof of exploitation and require tuning in a real environment.

## 7. References

1. CVE Program, CVE-2026-85046 record: https://www.cve.org/CVERecord?id=CVE-2026-85046
2. Google Chrome Stable Channel Update (September 2026), CVE-2026-85046: https://chromereleases.googleblog.com/2026/09/stable-channel-update-for-desktop_01882797386.html
3. CVE Program, CVE-2026-87491 record: https://www.cve.org/CVERecord?id=CVE-2026-87491
4. Google Chrome Stable Channel Update (September 2026), CVE-2026-87491: https://chromereleases.googleblog.com/2026/09/stable-channel-update-for-desktop_0808145027.html
5. NVD, CVE-2026-85880: https://nvd.nist.gov/vuln/detail/CVE-2026-85880
6. Microsoft Security Response Center, CVE-2026-85880: https://msrc.microsoft.com/update-guide/vulnerability/CVE-2026-85880
7. BlueMoon research repository (assignment reference): https://github.com/AmpedWasTaken/BlueMoon-Windows-Exploit-Chain

**Source handling note:** CVE descriptions and fixed-before versions should be rechecked against the relevant vendor advisory
for the candidate's operating system and browser channel before operational use.
