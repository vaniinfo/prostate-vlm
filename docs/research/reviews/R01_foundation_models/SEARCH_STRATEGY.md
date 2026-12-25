# R01 search strategy (draft v0.1, for review)

**Status: PROPOSED.** This is the planned method for the review, plus a log of the
*scoping searches* run on 2026-12-25 to judge whether the review is feasible.
Those scoping searches are **not** the review's formal search. The formal search
starts only after the protocol is approved and registered.

## 1. Review type and why

**Proposed design: a scoping review.**
- Method: the JBI scoping-review method (Peters et al., *JBI Evid Synth*
  2020, doi:10.11124/JBIES-20-00167), building on Arksey & O'Malley 2005
  (doi:10.1080/1364557032000119616) and Levac et al. 2010
  (doi:10.1186/1748-5908-5-69).
- Reporting: PRISMA-ScR (Tricco et al., *Ann Intern Med* 2018,
  doi:10.7326/M18-0850). Searches reported with PRISMA-S (Rethlefsen et al.,
  *Syst Rev* 2021, doi:10.1186/s13643-020-01542-z).

**Why a scoping review rather than a systematic review?**
- Munn et al. 2018 (doi:10.1186/s12874-018-0611-x) list four purposes of a
  scoping review: map a body of literature, clarify concepts, find gaps and
  look at how research is done. R01 does all four:
  - it maps a new and mixed literature;
  - it clarifies what "vision-language" means in practice;
  - it locates gaps by capability;
  - it audits research conduct (data overlap, released weights).
- The included studies measure very different things: segmentation Dice,
  detection AUROC, PI-RADS agreement, retrieval recall, report fields. Pooling
  them into one effect size would not be meaningful.
- No validated risk-of-bias tool exists yet for foundation-model or VLM
  studies. QUADAS-AI had not been published as a final tool when we searched
  PubMed on 2026-12-25.
- A systematic review with meta-analysis could follow later on one narrow,
  comparable question (for example, detection AUROC on external PI-CAI-style
  tests). That decision is left for later.

## 2. Question in PCC form

PCC stands for Population, Concept, Context, the JBI question format.

| Element | Draft definition |
|---|---|
| **Population** | Prostate MRI examinations (bpMRI or mpMRI), and AI models developed or tested on them |
| **Concept** | Foundation models (self-supervised or large pretrained encoders), vision-language models, multimodal large language models, and language models applied to prostate MRI reports. Supervised CNNs are included only as reference points. Every study is coded by **input type** (image / text / both) and **capability** (see [CAPABILITY_TAXONOMY.md](CAPABILITY_TAXONOMY.md)) |
| **Context** | Any clinical or research setting. Publication years 2019–present. Peer-reviewed papers, conference papers and preprints, each **labelled separately** |

**Draft review questions:**
1. Which foundation models and VLMs have been tested on prostate MRI, and which of them actually read MRI pixels at inference?
2. Which clinical capabilities (anatomy, localisation, measurement, detection, interpretation, language, evidence verification) have been tested, and with what evidence (external test, reader study, prospective use)?
3. How often do papers disclose the pretraining data, and how often could pretraining overlap the public test sets (PI-CAI, PROSTATEx, Prostate158, UCLA Prostate-MRI-US-Biopsy)?
4. How do report-only language models compare, in tasks and evidence, with image-reading models?

## 3. Eligibility criteria (draft)

**Include:**
- primary studies that apply a foundation model, VLM, multimodal LLM or LLM to
  prostate MRI images **or** prostate MRI report text;
- general-MRI foundation models **only if** they report a prostate-specific
  result;
- benchmarks that contain prostate MRI items.

**Exclude:**
- non-MRI prostate imaging (PSMA PET/CT, micro-ultrasound, pathology slides),
  kept in a separate "adjacent" list;
- CNN-only detection studies, which are cited from existing systematic reviews
  rather than re-reviewed;
- editorials without data.

Reviews are charted separately (see
[EXISTING_REVIEW_COMPARISON.md](EXISTING_REVIEW_COMPARISON.md)).

**Publication status labels:**

| Label | Meaning |
|---|---|
| PR | Peer-reviewed journal |
| CONF | Peer-reviewed conference (MICCAI, ICML, ISBI, EMBC) |
| PP | Preprint (arXiv, medRxiv, Research Square) |
| ABS | Only the abstract could be read |

## 4. Information sources

| Source | Scoping search (2026-12-25) | Formal search (planned) |
|---|---|---|
| PubMed / MEDLINE | Yes (searches P1–P20, S1–S14) | Yes |
| arXiv | Yes (arXiv API, searches S15–S19, S28) | Yes, date-bounded API query |
| medRxiv | Web search only (the available tool cannot keyword-search) | Yes |
| Embase, Scopus, Web of Science | **No** (no access) | **Required** (needs institutional access) |
| IEEE Xplore, ACM DL | **No** (reached only indirectly through PubMed and arXiv) | Required for conference papers |
| Google Scholar | **No** | Supplementary (first 200 results) |
| Citation chasing | Partial (reference lists of EmbeddingProstate and Tordjman 2026) | Forward and backward, for all included studies |
| GitHub / Hugging Face | Licence checks for 7 repositories | Repeat at data extraction |

## 5. Search strings used in the scoping searches

The verbatim strings, hit counts and screening counts are logged in the
evidence files:
- **Prostate-specific models:** 29 searches (S1–S29).
  [evidence/R01_prostate_specific_findings.md §1](evidence/R01_prostate_specific_findings.md)
- **General and medical models on MRI:**
  [evidence/R01_general_medical_findings.md §1](evidence/R01_general_medical_findings.md)
- **Existing reviews and methods:** 20 PubMed searches and 6 web/arXiv searches.
  [evidence/R01_existing_reviews_and_methods.md §1](evidence/R01_existing_reviews_and_methods.md)

**Draft core string for the formal search** (PubMed syntax; to be adapted for
each database and peer-reviewed by a librarian using the PRESS checklist):

```
(prostat*[tiab])
AND (MRI[tiab] OR "magnetic resonance"[tiab] OR mpMRI[tiab] OR bpMRI[tiab] OR PI-RADS[tiab])
AND ("foundation model*"[tiab] OR "self-supervised"[tiab] OR "vision-language"[tiab]
     OR "vision language"[tiab] OR "multimodal large language"[tiab] OR "large language model*"[tiab]
     OR LLM*[tiab] OR GPT*[tiab] OR CLIP[tiab] OR "contrastive"[tiab] OR "report generation"[tiab]
     OR "visual question answering"[tiab] OR "zero-shot"[tiab] OR "text-guided"[tiab])
```

Lessons from the scoping searches:
- In the MCP tool, "generation" was auto-expanded, which inflated S2 to 587
  noisy hits. Use explicit field tags.
- "Claude" matched author names (S5).
- The VQA / report-generation query (S9) returned only one irrelevant hit.
  The absence of prostate VQA studies is itself a finding.

## 6. Selection and charting

- **Screening:** two independent reviewers on a calibration sample of at least
  10% of records, with agreement recorded. Conflicts are resolved by discussion,
  with a third person if needed. This follows Levac 2010.
- **Charting form:** pilot it on 10 studies, then revise. Charted fields
  (from the master tables in the evidence files):
  - input type at inference;
  - sequences and dimension (2D/3D);
  - model class;
  - training and pretraining data;
  - evaluation data and whether it is external;
  - capability codes;
  - author-reported results, with table numbers;
  - reader study or prospective use;
  - code, weights and licence;
  - overlap risk with public test sets;
  - reporting completeness against CLAIM 2024, TRIPOD+AI or TRIPOD-LLM.
    This is descriptive only. **It is not a risk-of-bias judgement.**
- **Synthesis:** counts plus a basic qualitative content analysis (Pollock et
  al. 2023, doi:10.11124/JBIES-22-00123). **No pooled effect sizes.**
- **Consultation:** radiologist co-authors review the taxonomy and the gap map.
  Levac 2010 treats this step as required; Arksey & O'Malley treat it as
  optional.

## 7. Registration

- PROSPERO does not currently accept scoping reviews. This was seen only in a
  search-engine excerpt of PROSPERO's eligibility page and must be confirmed
  manually.
- **Proposed: register the protocol on OSF Registries (free) before screening
  begins.**

## 8. Known limitations of the scoping searches so far

- One screener (an AI research agent), no second reviewer.
- No Embase, Scopus, Web of Science, IEEE Xplore or Google Scholar.
- Broad PubMed queries were screened by relevance rank only.
- Web-search results cannot be reproduced exactly.
- Several key papers could be read as abstract only. They are listed in
  [REFERENCE_INVENTORY.md](REFERENCE_INVENTORY.md) §4.
- The search date is 2026-12-25. This field moves fast: two of the closest
  reviews appeared in November 2026. The search must be re-run at protocol
  registration and again before submission.
