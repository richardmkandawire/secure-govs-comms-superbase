# Test Report — SecureGovComms

**Assignment Token:** RM26-HM5L-YA26 | **Registration No.:** 24311351026  
**Version:** Draft 0.1  
**Date:** 2026-11-26  
**Status:** Template — no final pass/fail claims.

## 1. Summary

| Metric | Target | Result | Evidence |
|---|---:|---:|---|
| Backend tests passed/failed | All required pass | 109 passed, 0 failed | 2026-11-30 local run |
| Characterization tests | >=20 | Not identified | TBD |
| Unit tests total | >=60 | 118 `test_*` AST count (unvalidated) | `docs/00-baseline/metrics-snapshot.md` |
| New code line coverage | >=80% | Not measured | TBD |
| New code branch coverage | >=70% | Not measured | TBD |
| Whole-system coverage | >=50% by v1.0.0 | Not measured | TBD |
| SAST OWASP Top 10 findings triaged | Completed | Not measured | TBD |
| Load probe p95 | <=1s @250 users | 2.256s (250 HTTP 200) | Local Django `/` endpoint; not a message-workload result |
| Reliability campaign | 8 hours | Not measured | TBD |

## 1.1 Measured baseline — 2026-11-30

| Measure | Target | Measured result | Evidence / limit |
|---|---:|---:|---|
| Django system check | 0 issues | 0 issues | Python 3.15.2, SQLite test configuration |
| Backend tests | All required pass | 109 passed, 0 failed | `python manage.py test --verbosity 1`, 297.245s |
| Frontend production build | Builds successfully | Passed | Vite 8.3.4, 1,497 modules; bundle-size warning only |
| HTTP load probe | p95 <=1s @250 concurrent users | p95 2.256s, 250/250 HTTP 200 | Local development server, SQLite, public `/` endpoint; 250 concurrent requests, 94.21 req/s, total 2.654s |
| Reliability campaign | 8 hours | Not measured | No timestamped failure log or Goel-Okumoto fit |
| 100k-record export | <=10 minutes | Not measured | No archive-export implementation or benchmark script found |

## 2. Executed runs

| Date | Rev/branch | Env | Command | Result | Log/artifact |
|---|---|---|---|---|---|
| 2026-11-21 | `4aa487b7` | Local Python 3.15.1 | `python manage.py test` (various) | No visible summary; stopped | `docs/00-baseline/test-coverage-baseline.md` |
| TBD |  | CI Python 3.12 | `python manage.py test` | TBD | GitHub Actions URL |

## 3. Signature Challenge evidence status

| SC | Automated test | DB inspection | Live demo | Status |
|---|---|---|---|---|
| SC-01 E2E encryption messages/files | Partial | Missing | Missing | Incomplete |
| SC-02 Clearance control | Partial | N/A | Missing | Incomplete |
| SC-03 Official records tamper-evident/policy | Partial | Partial | Missing | Incomplete |
| SC-04 MFA + revoked device cannot decrypt new messages | Partial | N/A | Missing | Incomplete |

## 4. Defects

See `docs/03-testing/defect-log.md`. Assignment requires >=5 real defects, including one real `git bisect` session.

## 5. UAT

Attach UAT form signed by the student playing the ICT security officer. Record name, registration number, role played, date, signature, scenario, outcome.