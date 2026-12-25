# Licensing

This repository's original code is Apache-2.0. **Nothing else used by the
project is covered by that license.** Each category below has its own terms,
and the most restrictive applicable term wins for any combined artefact (for
example, a checkpoint trained on a non-commercial dataset).

The repository is **public**. Before committing anything, check it is allowed
to be published under the terms below.

## 1. Original project source code

| Item | License |
|---|---|
| Code, configs, tests, scripts, docs written for this project | [Apache-2.0](../LICENSE) |

Contributions are accepted under Apache-2.0 (Section 5 of the license).

## 2. Third-party software dependencies

Installed into the project virtual environment, not redistributed in this
repository. Licenses below are read from installed package metadata
(`importlib.metadata`), not from memory; re-check when versions change.

| Package | Version (2026-12-21) | License (package metadata) | Used for |
|---|---|---|---|
| numpy | 2.5.5 | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 | core |
| PyYAML | 6.0.5 | MIT | core (configs) |
| psutil | 7.2.2 | BSD-3-Clause | core (environment inspection) |
| pytest | 9.2.0 | MIT | dev |
| ruff | 0.17.8 | MIT | dev |

Deep-learning, imaging and visualisation extras (installed 2026-12-21; exact
versions in `requirements-gpu.txt`):

| Package | Version | License (package metadata; *full text in metadata* = see package) |
|---|---|---|
| torch | 2.15.0+cu132 | Apache-2.0 AND BSD-2/3-Clause AND MIT AND others (compound) |
| torchvision | 0.29.2+cu132 | BSD |
| monai | 1.6.2 | Apache-2.0 |
| torchio | 1.2.1 | Apache-2.0 |
| transformers | 5.27.1 | Apache-2.0 |
| huggingface_hub | 2.8.0 | Apache-2.0 |
| tokenizers / safetensors | 0.23.3 / 0.8.0 | Apache-2.0 |
| timm | 1.0.32 | Apache-2.0 |
| open_clip_torch | 4.3.0 | MIT |
| scikit-learn | 1.10.0 | BSD-3-Clause |
| scipy | 1.18.1 | BSD-style (*full text in metadata*) |
| pandas | 3.1.2 | BSD-3-Clause |
| SimpleITK | 2.6.0 | Apache-2.0 |
| nibabel | 5.5.0 | MIT |
| pydicom | 3.0.2 | MIT |
| pynrrd | 1.1.4 | MIT-style (*full text in metadata*) |
| matplotlib | 3.11.2 | Matplotlib license (PSF-based; *full text in metadata*) |

The CUDA runtime libraries pulled in by the PyTorch wheels are under NVIDIA's
own license terms. Note that a permissive *code* license (e.g. open_clip, MIT)
says nothing about the *weights* loaded through it — see §3.

## 3. Pretrained models and weights

Model weights are **never committed** (`.gitignore` blocks `*.pt`, `*.pth`,
`*.ckpt`, `*.safetensors`, `*.bin`, `*.onnx`). They are downloaded by each
user from the original source after accepting its terms. Several medical models
are gated behind license acceptance and may restrict use (e.g. no clinical use,
attribution requirements, acceptable-use policies).

Per-model code and weight licenses are recorded and sourced in
[MODEL_COMPARISON.md](MODEL_COMPARISON.md) and `docs/evidence/models.csv`.
A model's code license and its weights license can differ; both are recorded.

## 4. Datasets

No dataset content is committed (see `.gitignore`, `data/README.md`). Each
user obtains data from the official source and agrees to its terms personally.
Per-dataset license, access route and redistribution terms are recorded and
sourced in the authoritative [DATASET_REGISTRY.md](DATASET_REGISTRY.md) (machine-readable: [DATASET_REGISTRY.csv](DATASET_REGISTRY.csv)). The Phase 1 records in [DATASETS.md](DATASETS.md) and `docs/evidence/datasets.csv` are kept as history.

Rules that follow from typical dataset terms:

- Respect non-commercial (NC) clauses; this project is non-commercial research.
- Do not redistribute images, masks or derived per-patient files (including
  preprocessed arrays and split files with patient IDs) unless the license
  explicitly permits it.
- Cite datasets as their terms require.
- Aggregate statistics may be published only if the dataset terms allow it.

## 5. Generated checkpoints and derived artefacts

Checkpoints we train are **derived works of both the pretrained weights and the
training data**. Their usable terms are the intersection of:

1. the license of every pretrained component (image/text encoder),
2. the license of every training dataset (e.g. a CC BY-NC dataset makes the
   checkpoint non-commercial at minimum),
3. this project's research-only, not-for-clinical-use policy.

Checkpoints are not committed to Git. Publishing a checkpoint (e.g. on
Hugging Face) requires an explicit decision by the project lead/mentor, a
model card stating the training data, inherited terms, intended use and
limitations, and a check that the data terms allow it.

## 6. External educational resources

Onboarding material may reference external tutorials, papers, figures and
courses. Link to them rather than copying; do not include third-party figures
or text excerpts beyond short quotations with attribution unless their license
permits reuse (e.g. CC BY with attribution). Papers are cited, not
redistributed. Synthetic data generated by project code is original work under
Apache-2.0 and contains no patient data.
