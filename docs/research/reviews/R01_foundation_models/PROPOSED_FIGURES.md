# R01 proposed figures (not drawn yet)

**Status: PROPOSED.**
- All figures would be **original schematics or charts made from charted
  data**.
- No figures will be reproduced from publications unless the licence is
  verified and recorded in
  [IMAGE_CREDITS.md](../../../assets/prostate-mri/IMAGE_CREDITS.md).
- No synthetic image will be shown as a clinical example.

| # | Figure | Content | Data source |
|---|---|---|---|
| F1 | PRISMA-ScR flow diagram | Records identified, screened, excluded (with reasons) and included | Formal search |
| F2 | The capability ladder | Seven capabilities (anatomy → localisation → measurement → detection → interpretation → language → verification) beside the radiologist's workflow steps | [CAPABILITY_TAXONOMY.md](CAPABILITY_TAXONOMY.md); [PROSTATE_MRI_CLINICAL_WORKFLOW.md](../../../PROSTATE_MRI_CLINICAL_WORKFLOW.md) |
| F3 | "What does the model actually look at?" | A four-way diagram of the meanings of "vision-language": fixed prompt / synthetic text / text used only in training / radiologist text at inference | Matrix §7 |
| F4 | Evidence heat map | Rows: models. Columns: capability codes. Cell shading: tested quantitatively, tested qualitatively, or not tested. Marker: external test | Matrix §2–§3 |
| F5 | Zero-shot performance versus chance | A dot plot per study: each study's result next to its chance level, marking preprint vs peer-reviewed | Matrix §4 |
| F6 | Timeline 2019–2026 | Model classes over time (CNN → SSL foundation model → CLIP-style → generative VLM → LLM) | Charted years |
| F7 | Pretraining/test overlap diagram | Public prostate datasets (PI-CAI ⊃ PROSTATEx, TCIA collections), linked to the models that pretrain on them or test on them | R02 [DATASET_TAXONOMY.md](../R02_datasets_and_validation/DATASET_TAXONOMY.md) + charted data |

Charts will follow the project's accessibility conventions:
- colour-blind-safe palette;
- direct labels instead of legends where possible.
