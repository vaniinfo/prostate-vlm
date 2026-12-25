# S01 compute and storage estimate (planning only)

**Status: PROPOSED.**
- Estimates are based on measured times from earlier runs where available.
  Those are marked **measured**; the rest are **estimates**.
- Hardware: one RTX 3090 (24 GB).
- The GPU is checked before every job, and Ollama is not stopped.

| Step | Basis | GPU time | CPU / other | Storage (D:) |
|---|---|---|---|---|
| OpenCLIP / BiomedCLIP embeddings, PI-CAI (8 strategies, 1,475 patients) | **measured**: 322–329 s each (v1, shared GPU) | already done; R3 reuses the stored R1 embeddings | — | existing |
| Nested probes for OpenCLIP and BiomedCLIP (R1–R3) | logistic regression; 5 outer × 5 inner folds × 9 C values | 0 | minutes | negligible |
| DINOv2 ViT-B/14 embeddings, PI-CAI (R1 ×3, R2) | similar size to ViT-B/16 CLIP | **est.** 10–20 min | — | < 1 GB |
| MedSigLIP-448 embeddings, PI-CAI | ENCODER_VLM_BENCHMARK_PREPARATION §4 | **est.** 15–30 min | probes: minutes | a few GB of weights + < 1 GB of embeddings |
| Zero-shot scoring (CLIP family) | text embeddings plus cosine scores | minutes | — | — |
| Research-test looks (new locked configurations) | inference only | **est.** < 10 min total | minutes | — |
| UCLA look (new arms, 750 patients) | inference only; existing preprocessing cache | **est.** 10–20 min total | bootstrap: minutes (**measured** v1: a few minutes) | < 1 GB |
| **UCSF** download | 1.6 TB zip | — | **est.** about 5 h at 100 MB/s to about 1 day at 20 MB/s | **about 1.6 TB, plus up to about 3.2 TB while extracting** (D: had 6.0 TB free) |
| UCSF adapter + label-free QA (HDF5 → our format; gland slice index) | new code; 973 files of 0.8–9.2 GB | — | **est.** 4–12 h of I/O-bound CPU | about 0.1–0.3 TB processed (est.) |
| UCSF look: locked CNNs (6 refits + 15 HBV fold models) and all eligible arms | inference only | **est.** 0.5–1 h | bootstrap: minutes | < 1 GB |
| Optional MRI-CORE / ProViCNet / ProFound | if eligible | **est.** < 1 h each | — | weights: a few GB |

## Totals

| Scope | GPU | Wall time | Storage |
|---|---|---|---|
| Without UCSF | **about 1–1.5 GPU-hours** | under a day, mostly waiting on gates | < 10 GB on D: |
| With UCSF | **about 2–3 GPU-hours** | about 1–3 days, dominated by download and conversion | about 2–3.5 TB on D: |

Nothing goes on C: (nearly full). No paid cloud.
