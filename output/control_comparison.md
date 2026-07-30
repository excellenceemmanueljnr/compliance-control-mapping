# Control comparison

Baseline: ISO/IEC 27001:2022 Annex A → NIST CSF 2.0, CIS Controls v8, and SOC 2 Trust Services Criteria.

> Analyst-authored draft crosswalk. A mapping indicates overlap, not equivalence, certification, or operating effectiveness.

## A.5.1 — Policies for information security

| Target | Control | Relationship | Confidence | Rationale |
|---|---|---|---|---|
| CIS Critical Security Controls v8 | 4 — Secure Configuration of Enterprise Assets and Software | supporting | low | CIS requires documented secure-configuration processes and therefore evidences one topic-specific policy area; it does not cover the enterprise-wide ISO policy objective. |
| NIST Cybersecurity Framework 2.0 | GV.PO-01 — Policy for managing cybersecurity risks | partial | high | Both require cybersecurity policy to be established and maintained; ISO also specifies communication and topic-specific policy needs. |
| SOC 2 Trust Services Criteria 2017 criteria (2022 points of focus) | CC5.3 — Policy and procedure deployment | partial | high | Both use policies and procedures to put control expectations into operation. |

## A.5.15 — Access control

| Target | Control | Relationship | Confidence | Rationale |
|---|---|---|---|---|
| CIS Critical Security Controls v8 | 5 — Account Management | supporting | medium | Account lifecycle management supports enforcement of access-control rules but does not cover the whole ISO control. |
| CIS Critical Security Controls v8 | 6 — Access Control Management | partial | high | CIS access control management implements granting, changing, reviewing, and revoking privileges. |
| NIST Cybersecurity Framework 2.0 | PR.AA-05 — Access permissions and authorizations | partial | high | Both address access rules, authorization, least privilege, and periodic review. |
| SOC 2 Trust Services Criteria 2017 criteria (2022 points of focus) | CC6.1 — Logical and physical access controls | partial | high | Both require logical and physical access restrictions over protected assets. |
| SOC 2 Trust Services Criteria 2017 criteria (2022 points of focus) | CC6.2 — Credential lifecycle | supporting | high | Credential authorization and removal support the ISO access-control lifecycle. |

## A.5.19 — Information security in supplier relationships

| Target | Control | Relationship | Confidence | Rationale |
|---|---|---|---|---|
| CIS Critical Security Controls v8 | 15 — Service Provider Management | partial | high | Both address governance and ongoing management of service-provider security risk. |
| NIST Cybersecurity Framework 2.0 | GV.SC-07 — Third-party risks | partial | high | Both require identification, assessment, treatment, and monitoring of supplier cybersecurity risk. |
| NIST Cybersecurity Framework 2.0 | GV.SC-08 — Supplier contract requirements | supporting | high | Contractual cybersecurity requirements are a key mechanism for managing supplier relationships. |
| SOC 2 Trust Services Criteria 2017 criteria (2022 points of focus) | CC9.2 — Vendor and business partner risk | partial | high | Both require risk management for vendors and business partners. |

## A.5.23 — Information security for use of cloud services

| Target | Control | Relationship | Confidence | Rationale |
|---|---|---|---|---|
| CIS Critical Security Controls v8 | 15 — Service Provider Management | partial | medium | Service provider inventory, classification, assessment, monitoring, and decommissioning support cloud service governance. |
| NIST Cybersecurity Framework 2.0 | GV.SC-07 — Third-party risks | partial | medium | Cloud providers are third parties whose cybersecurity risk must be assessed and monitored; ISO additionally covers cloud acquisition, use, and exit. |
| SOC 2 Trust Services Criteria 2017 criteria (2022 points of focus) | CC9.2 — Vendor and business partner risk | partial | medium | Cloud-service risk is a subset of vendor and business-partner risk. |

## A.5.24 — Information security incident management planning and preparation

| Target | Control | Relationship | Confidence | Rationale |
|---|---|---|---|---|
| CIS Critical Security Controls v8 | 17 — Incident Response Management | partial | high | CIS incident response management covers roles, plans, communications, exercises, and post-incident review. |
| NIST Cybersecurity Framework 2.0 | GV.SC-10 — Supply chain plans | supporting | medium | Supply-chain incident coordination is one component of broader incident preparation. |
| NIST Cybersecurity Framework 2.0 | RS.MA-01 — Incident response plan execution | partial | high | Prepared incident plans, roles, and coordination enable plan execution. |
| SOC 2 Trust Services Criteria 2017 criteria (2022 points of focus) | CC7.4 — Incident response | partial | high | Both require defined capabilities for responding to security incidents. |

## A.5.30 — ICT readiness for business continuity

| Target | Control | Relationship | Confidence | Rationale |
|---|---|---|---|---|
| CIS Critical Security Controls v8 | 11 — Data Recovery | supporting | medium | Data recovery controls support ICT continuity but cover only the backup and restoration portion. |
| NIST Cybersecurity Framework 2.0 | RC.RP-01 — Recovery plan execution | partial | high | Both address execution of recovery capabilities to restore operations. |
| SOC 2 Trust Services Criteria 2017 criteria (2022 points of focus) | CC9.1 — Business disruption risk mitigation | partial | high | Both address risk mitigation and readiness for disruptions to operations. |

## A.8.13 — Information backup

| Target | Control | Relationship | Confidence | Rationale |
|---|---|---|---|---|
| CIS Critical Security Controls v8 | 11 — Data Recovery | partial | high | CIS covers backup automation, protection, isolation, and restoration testing. |
| NIST Cybersecurity Framework 2.0 | PR.DS-11 — Data backups | partial | high | Both require backups to be created, protected, maintained, and tested. |
| SOC 2 Trust Services Criteria 2017 criteria (2022 points of focus) | CC9.1 — Business disruption risk mitigation | supporting | medium | Backup and restoration capabilities are a common mitigation for business disruption risk. |

## A.8.15 — Logging

| Target | Control | Relationship | Confidence | Rationale |
|---|---|---|---|---|
| CIS Critical Security Controls v8 | 8 — Audit Log Management | partial | high | CIS specifies collection, storage, protection, centralization, review, and retention of audit logs. |
| NIST Cybersecurity Framework 2.0 | DE.CM-03 — Personnel activity monitoring | partial | medium | Monitoring user activity and technology usage depends on relevant logging; the NIST outcome is narrower. |
| SOC 2 Trust Services Criteria 2017 criteria (2022 points of focus) | CC7.2 — Security event monitoring | partial | high | Security-event monitoring relies on collecting and analyzing logs and anomalies. |
| SOC 2 Trust Services Criteria 2017 criteria (2022 points of focus) | CC7.3 — Security event evaluation | supporting | medium | Logged event evidence supports evaluation and incident determination. |

## A.8.25 — Secure development life cycle

| Target | Control | Relationship | Confidence | Rationale |
|---|---|---|---|---|
| CIS Critical Security Controls v8 | 16 — Application Software Security | partial | high | CIS application software security covers secure processes, design, components, testing, and remediation. |
| NIST Cybersecurity Framework 2.0 | PR.PS-06 — Secure software development practices | partial | high | Both integrate security practices throughout the software development life cycle. |
| SOC 2 Trust Services Criteria 2017 criteria (2022 points of focus) | CC8.1 — Change management | partial | high | SOC 2 change management covers secure authorization, design, development, testing, and implementation of changes. |

## A.8.28 — Secure coding

| Target | Control | Relationship | Confidence | Rationale |
|---|---|---|---|---|
| CIS Critical Security Controls v8 | 16 — Application Software Security | partial | high | CIS application security includes secure coding standards, component management, code analysis, and testing. |
| NIST Cybersecurity Framework 2.0 | PR.PS-06 — Secure software development practices | partial | high | Secure coding is a core secure-software-development practice. |
| SOC 2 Trust Services Criteria 2017 criteria (2022 points of focus) | CC8.1 — Change management | supporting | medium | Controlled development and testing of changes support secure coding but do not prescribe all coding practices. |

## A.8.8 — Management of technical vulnerabilities

| Target | Control | Relationship | Confidence | Rationale |
|---|---|---|---|---|
| CIS Critical Security Controls v8 | 7 — Continuous Vulnerability Management | partial | high | CIS provides detailed vulnerability discovery, prioritization, patching, and remediation practices. |
| NIST Cybersecurity Framework 2.0 | ID.RA-01 — Vulnerability identification | partial | high | Both require vulnerabilities to be identified, recorded, and characterized. |
| NIST Cybersecurity Framework 2.0 | ID.RA-08 — Vulnerability disclosure processes | supporting | medium | Vulnerability disclosure intake supports identifying and addressing externally reported weaknesses. |
| SOC 2 Trust Services Criteria 2017 criteria (2022 points of focus) | CC7.1 — Configuration and vulnerability detection | partial | high | Both address detecting new vulnerabilities and acting on identified exposure. |

## A.8.9 — Configuration management

| Target | Control | Relationship | Confidence | Rationale |
|---|---|---|---|---|
| CIS Critical Security Controls v8 | 4 — Secure Configuration of Enterprise Assets and Software | partial | high | CIS provides prescriptive secure-configuration processes for assets, software, and network infrastructure. |
| NIST Cybersecurity Framework 2.0 | PR.PS-01 — Configuration management | partial | high | Both directly address establishing and applying configuration management practices. |
| SOC 2 Trust Services Criteria 2017 criteria (2022 points of focus) | CC7.1 — Configuration and vulnerability detection | partial | medium | Monitoring configuration changes supports configuration management but does not cover the full lifecycle. |
| SOC 2 Trust Services Criteria 2017 criteria (2022 points of focus) | CC8.1 — Change management | supporting | medium | Authorized and tested changes support controlled configuration baselines. |
