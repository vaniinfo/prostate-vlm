# Paired prostate MRI–text data: assessment

Question: what image–text data exists for Track B, and which sub-track
(B1 annotation-derived text, B2 authentic reports, B3 sequential) can each
source support? Evidence: [`evidence/paired_data_sources.json`](evidence/paired_data_sources.json),
[`evidence/datasets.json`](evidence/datasets.json), [`evidence/literature.json`](evidence/literature.json).

Scope of the search (documented in the evidence search logs): TCIA, Grand
Challenge, Zenodo, PhysioNet, Hugging Face datasets, Kaggle, dataset papers'
data-availability statements, PubMed/arXiv literature on prostate MRI report
studies. This was a broad targeted search, **not a formal systematic review**.

## 1. Findings

### 1.1 Public data with authentic report text

| Source | What exists | Size | Usable for |
|---|---|---|---|
| **TCIA PROSTATE-DIAGNOSIS** ✔︎ | Official page: the XLS "contains pathology biopsy and excised gland tissue reports and the MRI radiology report for most subjects" | 92 subjects listed / 87 with images; clinical XLS covers ~54 subjects (agent-reported). 1.5 T endorectal, T1W/T2W/DCE, no DWI listed | B2 **qualitative pilot / evaluation probe only**. Report content, language and completeness not yet inspected. |

No other public prostate MRI dataset with authentic free-text reports was found.
Explicit negative evidence:

- **PI-CAI**: structured fields derived from reports (PSA, PSA density, volume
  "as stated in the radiology report"; routine per-lesion PI-RADS added 2026), but
  **no report text**. The CCELLA authors (IEEE TBME 2025, full text read) state:
  "Neither public dataset [PI-CAI, Prostate158] included clinical reports with
  their images."
- **Prostate-MRI-US-Biopsy, PROSTATEx, Prostate158, fastMRI Prostate,
  QIN-Prostate**: no report text in collection descriptions (some checked only
  via summaries — see evidence).
- **BIMCV-Prostate** (restricted): project page says medical reports are
  *planned for future versions* — **watch item**.
- **RADSet (Hugging Face)**: 100 synthetic, radiologist-validated PI-RADS
  reports, **no images** — useful only for testing report parsers.

### 1.2 Controlled-access / consortium sources (unverified details)

| Source | Status | Reports? |
|---|---|---|
| ProstateNet / ProCAncer-I (EU, via EUCAIM / Cancer Image Europe) | Controlled; size from search snippets only (≈14k patients) | Unknown — clinical metadata described, no evidence of free text |
| CHIMERA challenge (MICCAI 2025) | Public challenge, MRI + pathology + clinical | No |
| PROMIS trial imaging (UK) | Used by EmbeddingProstate; access route not confirmed | Unknown |
| MIMIC-IV-Note (PhysioNet credentialed) | Radiology notes, may include some prostate MRI reports | Text only, **no images**; not checked |

### 1.3 Institutional cohorts with MRI–report pairs (not released)

| Study | Data | Released? |
|---|---|---|
| EmbeddingProstate (arXiv 2611.35785, preprint) ✔︎ | 10,681 training exams with reports, three hospitals | No (code/weights promised on acceptance) |
| Prost-LM (npj Digit Med 2026) ✔︎ | 3,940 patients (abstract), seven hospitals | No availability statement found |
| A4-MR (arXiv 2610.13056) ✔︎ | ~1,000 proprietary prostate studies (Dataset B) | No |
| Bosma et al. (Radiol AI 2023) | 6,380 patients / 7,756 exams, Radboudumc reports used for pseudo-labels | Reports not released |
| CONTEXT-PCa protocol (arXiv 2611.19082) | 4,540 patients / 6,022 cases (UCLH) | No |
| Chen et al. (ISBI 2024) | 1,837 patients / 2,601 scans | No |
| CCELLA (IEEE TBME 2025) | Institutional clinical text | No |

**Conclusion:** large authentic MRI–report pairs exist only inside hospitals.
Every published prostate report-aligned model used institutional data that was
not released.

## 2. What this means for Track B

| Sub-track | Feasible with open data? | Data | What results can claim |
|---|---|---|---|
| **B1** annotation-derived text | **Yes** | PI-CAI public (lesion ISUP, location via masks, routine PI-RADS, PSA, PSAD, volume, biopsy type); Prostate-MRI-US-Biopsy (core Gleason, UCLA score, PSA) for an external set | Alignment between images and **the information in the labels**. Retrieval on B1 text is close to label matching; it is **not** evidence of report understanding. B1 text must never be called a radiology report. |
| **B2** authentic reports | **No, not with public data at useful scale** | Requires an institutional partner (IRB/ethics approval, DUA, de-identification) | Genuine image–report alignment. |
| **B3** B1 → B2 | Only after B2 data exists | — | Whether annotation pretraining helps report alignment. |

Report-NLP literature relevant to future B2 work (all peer-reviewed, author-reported):
- Extracting **explicitly stated** PI-RADS/fields with local open-weight LLMs:
  ~95–99 % accuracy (Di Palma et al., *Tomography* 2025; Firoozeh et al.,
  *Radiology: Imaging Cancer* 2026).
- **Inferring** PI-RADS from findings text is much weaker (κ ≈ 0.54; TZ κ 0.077 —
  Kadirli et al., *Eur J Radiol* 2026); PI-RADS 3 is the consistent failure class;
  LLMs can hallucinate categories (e.g. "PI-RADS 6", Lee et al., *BJR* 2025).
- ⇒ For B2, extract stated labels; do not infer them. Keep report-derived
  labels separate from pathology labels.

## 3. Pathways to authentic report data (B2)

Ordered by realism for a student team supervised by a mentor:

1. **Academic collaboration with a radiology department** — the only route to
   meaningful scale. Needs a clinical PI, ethics approval, a data use agreement,
   on-site de-identification, and probably on-premise compute (reports must not
   leave the institution or go to external APIs). Months of lead time.
2. **Watch BIMCV-Prostate** for a release that includes reports.
3. **PROSTATE-DIAGNOSIS** — inspect the XLS (after Phase 2 approval) to
   determine whether report text is usable for a small qualitative B2 probe
   (e.g. 50-ish cases, zero-shot retrieval sanity check, not training).
4. **EmbeddingProstate** — if weights are released, it becomes the strongest
   available report-aligned prostate encoder to *benchmark* (Track A), even
   though its data stays private.

## 4. Recommendation

Proceed with **B1 as a clearly scoped pipeline-validation and
label-alignment study**, not as a report-understanding model. Keep B2/B3 as
**conditional** work that starts only if an institutional data partnership is
secured; the mentor should decide whether to pursue one. See
[PHASE_1_SUMMARY.md](PHASE_1_SUMMARY.md) for the overall Track B recommendation.

## 5. Unverified items

ProstateNet size/access/report content; CHIMERA details; PROMIS access;
MIMIC-IV-Note prostate MRI content; PROSTATE-DIAGNOSIS report content; whether
Prostate158/PROSTATEx pages mention reports (checked via summaries only).
