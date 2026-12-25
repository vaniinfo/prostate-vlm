# S06 clinical collaboration requirements (proposed)

**Status: PROPOSED (2026-12-25).**
- No partner has been approached.
- No physician has been recruited.
- No case has been distributed.

## 1. People

| Role | Number | Requirement |
|---|---|---|
| Clinical lead (co-investigator) | 1 | Subspecialty prostate MRI radiologist. Owns the clinical design, the reference standard and the ethics submission at the partner site. |
| Usability participants (Stage 1) | 5–8 | A mix of experience levels (residents, general radiologists, experts) |
| Pilot readers (Stage 2) | 4–6 | As above. They may overlap with Stage 1 only if the Stage 1 cases are excluded. |
| Formal readers (Stage 3) | ≥ 8–12 (to be sized) | From more than one institution if possible. Experience levels pre-specified (e.g. < 500 vs ≥ 500 prostate MRI reads). |
| Methodologist / statistician | 1 | MRMC design and analysis |
| Urologist (advisory) | 1 | The relevance of the biopsy-decision endpoint |

**Readers do not take part in S02/S03 reference annotation for the same
cases**, to avoid recall of cases and of the AI design.

## 2. What the partner would provide (if partner cases are used)

- Retrospective bpMRI exams with:
  - histopathology (targeted and systematic biopsy or prostatectomy), or
  - follow-up for MRI-negative patients.
- De-identified at the partner site, under its procedures, **before**
  anything leaves the site.
- A data-use agreement covering:
  - purpose;
  - storage (local, on encrypted project storage; no cloud);
  - retention and destruction;
  - no redistribution;
  - publication of aggregate results only;
  - no re-identification attempts.
- Ethics approval or an exemption determination from the partner's review
  board. A reader study with deception (seeded errors) usually needs review
  even if the images are de-identified.

## 3. Infrastructure

| Need | Notes |
|---|---|
| A reading environment | A local DICOM viewer that shows the AI display, or a research reading platform installed **on premises**. No cloud viewers for partner data. |
| An AI display | Renders A1–A4 identically across cases. Prototyped in Stage 1. |
| A response capture form | Structured per lesion and per patient; time stamps |
| Scheduling | Sessions separated by a ≥ 4-week washout; about 1–2 h per session |

## 4. Recognition and compensation

- Authorship or acknowledgement follows ICMJE criteria, agreed in writing
  before Stage 3.
- Any reader compensation is decided by the lead and the partner. The
  project uses no paid cloud services.

## 5. What the project must have ready before approaching a partner

1. A one-page study summary in plain language for radiologists (not yet
   written; needs lead approval).
2. A decision on controlled vs real AI ([CANDIDATE_DESIGN.md](CANDIDATE_DESIGN.md) §2).
3. A Stage 1 display prototype built on public de-identified data, with no
   partner data.
4. A draft data-use agreement checklist and an ethics summary.
