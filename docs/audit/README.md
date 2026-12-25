# Audit and sprint reports

The permanent record of the v1.0 readiness audit (2026-11-26) and of the
sprints that act on it. The current state of each risk is kept in
[`../RISK_REGISTER.md`](../RISK_REGISTER.md); these reports are snapshots and
are not updated afterwards.

| Document | What it is |
|---|---|
| [FusionToGitHub_v1_Audit_Report.md](FusionToGitHub_v1_Audit_Report.md) | The v1.0 readiness audit: findings, evidence, maintainer questions Q1–Q17 and the sprint plan |
| [annexes/ANNEX-3_Fusion_Platform_UX_workpaper.md](annexes/ANNEX-3_Fusion_Platform_UX_workpaper.md) | Audit workpaper: Fusion platform and user experience |
| [annexes/ANNEX-7_Docs_OSS_Branding_workpaper.md](annexes/ANNEX-7_Docs_OSS_Branding_workpaper.md) | Audit workpaper: documentation, open-source hygiene and branding |
| [S3_Implementation_Report.md](S3_Implementation_Report.md) | Sprint S3: testability and application architecture (developed as 0.5.0, shipped in 0.6.0) |
| [S4_Implementation_Report.md](S4_Implementation_Report.md) | Sprint S4: Fusion integration and export reliability (0.6.0) |
| [S5_Implementation_Report.md](S5_Implementation_Report.md) | Sprint S5: user experience and branding (0.7.0), with its independent reviews; the R-21 E4 follow-up is recorded in the risk register |
| [S6_Implementation_Report.md](S6_Implementation_Report.md) | Sprint S6: documentation and community (0.8.0) |
| [S7_Implementation_Report.md](S7_Implementation_Report.md) | Sprint S7: release candidate preparation (0.9.0 = 1.0.0 release candidate 1), with the pre-release reviews |
| [RC4_Implementation_Report.md](RC4_Implementation_Report.md) | 0.9.3 (1.0.0 release candidate 4): corrections from the independent audit of 0.9.2 (2026-12-05), the review of the simulated Fusion API, verification, and the road from 0.9.3 to 1.0.0. Its §12 is the addendum for 0.9.4 (release candidate 5): the maintainer's decisions of 2026-12-06 and the correction of risk R-30. Its §13 is the addendum for 0.9.5 (release candidate 6): what the first session in Fusion showed, and the corrections of DEF-002, DEF-003 and DEF-004 |
| [RC7_Implementation_Report.md](RC7_Implementation_Report.md) | 0.9.6 (1.0.0 release candidate 7): the correction of DEF-005 with its evidence, independent review and regression tests; the Autodesk Marketplace preparation; verification; what remains |
| [V1_Readiness_Assessment.md](V1_Readiness_Assessment.md) | v1.0 readiness assessment: Definition of Done, risks, what remains |
| [V1_Traceability_Matrix.md](V1_Traceability_Matrix.md) | Every audit backlog finding traced to implementation, tests and live criteria; the independent audit's findings IA-01 to IA-18 in its last section |
| [workpapers/r21_ext_transport_probe.py](workpapers/r21_ext_transport_probe.py) | Reproduction for risk R-21: repository config starting a program (`ext::`) in a token-carrying Git process |
| [workpapers/r21_probe.py](workpapers/r21_probe.py) | Reproduction for risk R-21: tracing, redirects, another repository on the same host, and the process environment |

## Notes

- The workpaper scripts use **synthetic tokens only**, local servers on
  127.0.0.1 and fake hosts (`git.example.invalid`), with system and global
  Git configuration switched off, so they can't touch real credentials or
  real repositories. Read a script before running it; run it with
  `python -I <script>` from the repository root.
- Local folder paths in these documents (the author's home, temporary and
  session folders) have been replaced with `<home>`, `<temp>`,
  `<scratchpad>` and `<repo>`. Nothing else was changed.
- Only two workstream workpapers were kept as annexes (3 and 7); as the
  report says, everything material from the other five workstreams is
  consolidated in the report itself.
- The independent audit of 0.9.2 (2026-12-05) was produced outside this
  repository and its deliverables are kept by the maintainer. Its findings are
  summarised in the 0.9.3 implementation report and traced in the
  traceability matrix.
- Statements about Fusion's behaviour in these reports are as tested at the
  time, mostly against simulated Fusion objects. The manual checklist
  ([`../../tests/MANUAL_CHECKLIST.md`](../../tests/MANUAL_CHECKLIST.md)) is
  where live results are recorded.
