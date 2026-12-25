# S06 governance (proposed)

**Status: PROPOSED (2026-12-25).**
- **The study is not approved.**
- Nothing in this folder may be described to anyone as an approved study.
- Nothing may be used to recruit physicians or distribute cases.

## 1. Approvals required, in order

| # | Approval | By whom | Before |
|---|---|---|---|
| 1 | Clinical and methodological review of this candidate design | Lead + clinical advisor + methodologist | Any further S06 work |
| 2 | Choice of controlled vs real AI, and of the case source | Lead | Stage 1 |
| 3 | Ethics approval or exemption (usability, pilot, formal; deception element) | Partner's and/or lead's institutional review board | Contacting any participant |
| 4 | Data-use agreement (if partner data are used) | Partner institution + lead | Receiving any data |
| 5 | Pre-registration of the Stage 3 protocol and analysis plan | Lead | Stage 3 |
| 6 | Any use of PI-CAI research-test or UCLA cases | Lead, separate pre-specified protocol | Using those cases |

## 2. Rules (in addition to [AGENTS.md](../../../../AGENTS.md))

- **No recruitment.** The coding agent and students do not contact
  physicians about S06. Only the lead does, after approval.
- **No case distribution.** No images, case lists or AI outputs are shared
  with anyone outside the project.
- **No cloud.** No uploads of images (public or partner) to cloud reading
  platforms or AI services.
- **Never committed:** reader identities, individual reader responses, case
  lists, partner data, AI outputs per case. Only aggregate results are
  committed, after approval.
- **Reader privacy:** readers are coded (R01…). The key is held by the lead
  outside the repository.
- **Deception:** seeded incorrect AI outputs need ethics approval, consent
  wording that discloses that outputs may be wrong, and a debrief.
- **No clinical use.** All reading is retrospective. No result reaches a
  patient's care.
- **Labelling:** S06 outputs are **proposed** until the study is approved
  and run.

## 3. Dependencies on other studies

| Study | What S06 needs from it |
|---|---|
| S02 | Whether VLM descriptions are grounded enough for arm A3 (real-AI option) |
| S03 | A verifier and its evidence display for arm A4 (real-AI option); the claim taxonomy for the controlled-AI option |
| S05 | Failure modes that guide which errors to seed |
| R03 | Reliability and reporting standards |
