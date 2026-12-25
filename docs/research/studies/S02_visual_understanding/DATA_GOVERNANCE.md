# S02 data-governance rules (proposed, draft v0.1)

**Status: PROPOSED (2026-12-25).**
- These rules add to [AGENTS.md](../../../../AGENTS.md) and
  [LICENSING.md](../../../LICENSING.md); they do not replace them.
- Where the two differ, the stricter rule applies.

## 1. No inference on clinical images before approval

- **No S02 model inference on any clinical image** (PI-CAI or other) until:
  - **G0**: this protocol is approved;
  - **G1**: model access and provenance are checked;
  - **G3**: data permissions are reviewed (§6).
  - The first permitted run is the **G4 pilot** on the 50-patient prompt set.
- **Before G4**, code may be tested only on synthetic arrays, blank images,
  and the tiny random-weight test models already used in `tests/`.

## 2. Which data, for what

| Data | S02 use | Rule |
|---|---|---|
| PI-CAI development pool (`picai_dev_pool_eval`) | Prompt set (50) and benchmark (240) | Allowed after G4/G6 approval. Licence CC BY-NC 4.0: non-commercial, with attribution. |
| PI-CAI research test (444) | None | Already observed. Not needed. |
| UCLA (Prostate-MRI-US-Biopsy) | None in v1 | Reserved for separately pre-specified VLM evaluations. Any use needs its own protocol (G7). `scripts/evaluate_external.py run` is never re-run. |
| UCSF ProstateMR | None | Unopened. No access request, no download, no outcomes. |
| Prostate158, Prostate-3T, others | None in v1 | Need a registry review and lead approval first. Any change in role is entered in the [dataset registry](../../../DATASET_REGISTRY.md) in the same change. |

## 3. What never leaves this machine

- **No cloud.** No hosted VLM APIs (GPT, Gemini, Claude or others), no Colab,
  and no cloud annotation platforms for images. Readers work on local copies
  of public de-identified data (§5).
- **Never committed** to the public repository:
  - rendered images or crops;
  - the item bank with patient or study IDs;
  - per-item model answers;
  - reader answers per item;
  - mismatched-image pairing lists;
  - model weights;
  - Hugging Face tokens.
- **Committed:**
  - question templates and paraphrases (with no patient data);
  - generator, renderer and parser code;
  - run specs;
  - frozen hashes of the item bank and the pairing list;
  - **aggregate** results (counts, rates and CIs per family and condition).

## 4. Licences and model terms

- **PI-CAI (CC BY-NC 4.0):**
  - Results and figures credit PI-CAI.
  - No commercial use.
  - Any future public release of a derived item bank needs a licence review
    and the lead's approval. It would be released as templates plus a
    generator that users run on their own PI-CAI copy, not as images.
- **Gated models** (MedGemma under the HAI-DEF terms; Gemma under the Gemma
  Terms of Use):
  - The lead reads and accepts the terms personally.
  - The agent never accepts terms, and never prints or commits tokens.
- **Model outputs** are research outputs. They are not shown as clinical
  advice, and every report says that the models are not cleared for clinical
  use.

## 5. Radiologist annotation data

- Readers see only public, de-identified PI-CAI images, in a local viewer
  (for example 3D Slicer or ITK-SNAP) or a local offline form.
- Reader identities are recorded as codes (R1, R2, R3). The code key is kept
  by the lead, outside the repository.
- Reader answers are research data, stored locally on D: with the item bank.
- Readers are told that their agreement statistics will be published in
  aggregate, by reader code only.

## 6. Permissions to review before G3/G4 (lead)

1. **Dataset terms:** confirm that PI-CAI CC BY-NC 4.0 covers rendering,
   annotation by collaborators and VLM evaluation. No sharing of images
   outside the team.
2. **Model terms:** HAI-DEF and Gemma terms, read by the lead for research
   evaluation on public de-identified data.
3. **Ethics determination:**
   - Public de-identified data is usually not human-subjects research, but
     the radiologists' own institutions may have rules.
   - If reader performance itself were studied, that would become a reader
     study (S06) and would need its own approval.
   - **S02 measures models, not readers**, but reader agreement is reported.
     The lead decides whether a formal determination is needed.
4. **Reader agreement:** a short written note of the role, the time
   commitment, local-only data handling, authorship or acknowledgement terms,
   and no payment from cloud or commercial sources.

## 7. Integrity rules

- References are fixed before model outputs exist. Readers never see model
  outputs while producing references.
- **Mode W** inputs are chosen without lesion information. Expert lesion
  masks are used only to score answers.
- **Label proxies** (PI-RADS, pathology text) appear only in C6 text
  conditions, and never in W-mode detection items.
- **Every look is logged:** run ID, date, model revision, item-bank hash and
  condition set. This goes in the experiment registry.
- **The benchmark set is run once per frozen configuration.** Prompt changes
  after G5 need a new version and a logged deviation.
