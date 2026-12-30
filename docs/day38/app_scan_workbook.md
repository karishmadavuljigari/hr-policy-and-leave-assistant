\# Day 38 — Application Security Scan Workbook



\## 1. Scan information



\- Project: HR Policy and Leave Assistant

\- Date: 30 December 2026

\- Branch: day38-handover

\- Scanners: Bandit 1.9.4 and pip-audit 2.10.1

\- Python: 3.12.10



\*\*Note:\*\* Field Ready `/app-scan` has not been verified or executed. These are local supporting scans, not proof of platform-specific scan completion.



\## 2. Scan results



\### Bandit



Command: `bandit -r app scripts`



\- Lines scanned: 4,144

\- Critical: 0

\- High: 0

\- Medium: 1

\- Low: 1



\### pip-audit



Commands:

\- `pip-audit`

\- `pip-audit -r requirements.txt`



Both scans found one known vulnerability: Pillow 13.0.0, CVE-2026-137940.



\## 3. Findings register



\### B-001 — Webhook URL handling



\- Scanner: Bandit

\- Rule: B310

\- Severity: Medium

\- Location: `app/services/notification\_service.py:50`



Finding: `urllib.request.urlopen` opens a URL supplied through `N8N\_WEBHOOK\_URL`.



Existing local configuration:

\- `http://localhost:5679/webhook/hr-leave-request`

\- `http://n8n:5678/webhook/hr-leave-request`



Assessment: The destination is environment-configured. No evidence has established that an untrusted user can control it. Local HTTP is intentional for current development and Docker networking.



Action: Document and review. Consider scheme and hostname validation and HTTPS for externally hosted production endpoints. No code remediation has been implemented.



Status: Open — review pending.



\### B-002 — Bearer token string



\- Scanner: Bandit

\- Rule: B105

\- Severity: Low

\- Location: `app/services/login\_service.py:41`

\- Actual value: `bearer`



Assessment: This is the standard OAuth bearer token type identifier, not a password or secret.



Action: Treat as a likely false positive. Retain the standard token-type value.



Status: Assessed — likely false positive.



\### D-001 — Pillow vulnerability



\- Scanner: pip-audit

\- Package: Pillow 13.0.0

\- CVE: CVE-2026-137940

\- Fixed version: None listed by pip-audit.



Description: A crafted TIFF image containing signed 32-bit integer pixels can trigger an integer overflow in Pillow ImageMath division or modulo operations with a divisor of -1, causing an application crash.



Dependency information:

\- `requirements.txt` explicitly pins `pillow==13.0.0`.

\- Streamlit 1.67.0 requires Pillow.

\- python-pptx 1.0.2 requires Pillow.



Exposure assessment:

\- No direct Pillow imports found in `app`.

\- No ImageMath or lambda\_eval usage found.

\- No UploadFile or file\_uploader usage found in `app`.



These checks reduce evidence of direct exposure but do not prove that indirect dependency paths cannot process images.



Action: Keep the dependency for now. Monitor for a verified fixed release, check compatibility, upgrade when appropriate, and rerun pip-audit.



Status: Open — remediation pending.



\## 4. Overall results



| Check | Result |

|---|---|

| Bandit Critical | 0 |

| Bandit High | 0 |

| Bandit Medium | 1 |

| Bandit Low | 1 |

| pip-audit vulnerabilities | 1 |

| Confirmed Critical/High dependency findings | None reported |



\## 5. Remediation and verification plan



1\. Confirm a fixed Pillow release through authoritative package and advisory information.

2\. Check compatibility with Streamlit and python-pptx.

3\. Update the dependency pin only after verification.

4\. Run the full test suite.

5\. Run Ruff.

6\. Rerun Bandit and pip-audit.

7\. Review webhook URL handling before production deployment.

8\. Obtain instructions or access for Field Ready `/app-scan`.



\## 6. Limitations



\- Bandit scanned `app` and `scripts`, not the entire repository.

\- pip-audit checks known dependency advisories; it does not prove exploitability.

\- No penetration test was performed.

\- No production environment scan was performed.

\- Field Ready `/app-scan` completion is not confirmed.



\## 7. Final assessment



Local scans reported no Critical or High findings. One Medium Bandit finding and one known Pillow dependency vulnerability remain open.



This workbook records local supporting evidence. It does not claim completion of the platform-specific `/app-scan` requirement.

