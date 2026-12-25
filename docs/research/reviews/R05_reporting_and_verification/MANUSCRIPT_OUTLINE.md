# R05 candidate manuscript outline (not a manuscript)

**Status: PROPOSED.**
- A skeleton for discussion only.
- No results or conclusions are claimed.
- The candidate verification framework is a proposal, not a validated method.

**Working title:** Generative AI in Prostate MRI Reporting: From Structured
Information Extraction to Image-Grounded Clinical Verification.

**Proposed design:** a scoping review (JBI / PRISMA-ScR) with three arms that
are kept explicitly separate:
1. text-only language models on prostate MRI reports;
2. image-based prostate MRI VLMs;
3. report-evaluation, grounding and verification methods from other
   modalities, judged for whether they could be adapted.

## 1. Introduction
- What a prostate MRI report must contain (PI-RADS v2.1, PRECISE).
- Why errors in side, zone, sector and size matter.
- The difference between a model that reads the report and a model that
  reads the image.
- Gap: Cavallo 2026 (perspective) and the absence of evidence synthesis.

## 2. Methods
- Search strategy (PubMed, arXiv, Embase, Scopus, IEEE, ACL Anthology).
- Eligibility for each arm.
- Charting:
  - input type;
  - task;
  - error categories;
  - reference standard;
  - radiologist validation;
  - whether the method could be adapted to prostate.
- Mapping onto the prostate error taxonomy.

## 3. Results
1. Text-only extraction and PI-RADS inference
   ([LITERATURE_INVENTORY.md](LITERATURE_INVENTORY.md) §1).
2. Image-based prostate work (§2). What was not found.
3. Evaluation metrics and their validation status (§3).
4. Grounding and evidence linking (§4).
5. Structured reporting (§5).
6. Reference standards for each statement type (§6).
7. Error type × method coverage ([EVIDENCE_MATRIX.md](EVIDENCE_MATRIX.md)).

## 4. Discussion
- What a prostate verification framework would need. Reference the
  [candidate framework](CANDIDATE_VERIFICATION_FRAMEWORK.md), labelled as a
  proposal.
- Data bottleneck: there are no public authentic reports.
- Limitations.

## 5. Figures (proposed, original)

| Figure | Content |
|---|---|
| F1 | Flow diagram |
| F2 | Text-only vs image-based: what each kind of model sees |
| F3 | Error taxonomy diagram on a schematic prostate sector map (original drawing) |
| F4 | Heat map of method × error type |
| F5 | Reference-standard ladder for each statement type |
| F6 | Candidate pipeline (proposal) |

## 6. Supplement
- Search strings.
- Charting form.
- PRISMA-ScR checklist.

**Relation to R01.** R01's language and verification layers overlap R05.
R01's novelty assessment (option C) lists merging the two as an option for
the lead.
