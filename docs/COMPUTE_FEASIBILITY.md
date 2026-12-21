# Compute feasibility

Status: 2026-12-21. Hardware facts are **measured** (see
[ENVIRONMENT.md](ENVIRONMENT.md)); resource needs for experiments are
**estimates** and are labelled as such. No training or model inference has
been run.

## 1. Measured environment

| Item | Value |
|---|---|
| GPU | NVIDIA RTX 3090, 24 GiB, compute capability 8.6, bf16 supported |
| Driver / CUDA | 610.88, supports CUDA 13.3 |
| PyTorch | 2.15.0+cu132 in project `.venv` (torch 2.16 rejected: MONAI 1.6.2 fails to import) |
| Verified on GPU | matmul, bf16 autocast, torchvision op, MONAI 3D ResNet-18 forward |
| CPU / RAM | 16 cores / 32 threads; 126 GiB RAM |
| Disk | D: ~6.3 TB free (project, data, Hugging Face cache via junction) |
| Lock files | `requirements.txt` (core), `requirements-gpu.txt` (full GPU env, 102 packages) |

**GPU sharing (measured):** free VRAM varied between **0.4–0.5 GiB** and
**21.5 GiB** across checks on the same day. Ollama (`llama-server`) loads models
on demand and releases them when idle. Per project policy it is **never stopped
automatically**; before any GPU job we check free memory and ask for
permission if another process must be stopped.

## 2. Estimated requirements

### Data

| Dataset | Download | Preprocessed (est.) |
|---|---|---|
| PI-CAI public | 26.9 GB (documented) | ~10–30 GB depending on resampling/crops (estimate) |
| Prostate-MRI-US-Biopsy | 80 GB (documented) | ~15–30 GB if only bpMRI subset kept (estimate) |
| Others (PROSTATE-DIAGNOSIS, NCI-ISBI, MSD05) | < 10 GB total | small |

Disk is not a constraint.

### Track A inference (estimates)

| Model class | VRAM | Feasible on 3090 | Notes |
|---|---|---|---|
| CLIP-style (CLIP, SigLIP2, BiomedCLIP, MedSigLIP) | 1–4 GB | Yes | Minutes for thousands of slices |
| 4–9B VLMs in bf16 (MedGemma 1.5 4B, Qwen2.5-VL-7B, Hulu-Med-7B, MedGemma 2 E4B) | 9–20 GB + KV cache | Yes, **only when Ollama has released VRAM** | Multi-slice prompts grow KV cache; limit slices (e.g. 8–16 key slices) |
| 26–32B VLMs | 15–20 GB in 4-bit | Tight | Quantisation changes behaviour — report it; optional only |
| RadFM 14B | ~28–30 GB bf16 | Only with 8-bit, unverified | Low priority |
| BiomedParse v2, MedSAM2, SAM-Med3D | < 8–16 GB | Yes | |

Throughput for 1,476-patient VQA sweeps is unknown until measured; budget a
pilot on ~50 patients first.

### Track B training (estimates)

| Configuration | Feasibility on one 3090 | Mitigations |
|---|---|---|
| 2D/2.5D slice-based CLIP, frozen or partially frozen image tower (ViT-B/ProViCNet/MedSigLIP) + BERT-base text tower | **Comfortable** | bf16 autocast, gradient checkpointing, cached frozen embeddings |
| Full fine-tuning of ViT-B + BERT-base, 224–448 px | Feasible | Batch size limited (CLIP benefits from large batches) → gradient accumulation does **not** add in-batch negatives; consider a memory bank/queue or cached negatives |
| 3D encoder (ProFound/Triad-scale) on bpMRI crops (~3×32×128×128) | Feasible with small batches | Frozen encoder + trainable projection first; patch/crop the gland region |
| Large 3D end-to-end CLIP at native resolution | Likely exceeds single-GPU budget | Not planned; would need cloud GPUs (requires explicit approval) |
| Supervised baselines (nnU-Net / PI-CAI baseline) | Feasible but slow (nnU-Net 5-fold on 1,500 cases ≈ days, estimate) | Use published PI-CAI baseline numbers where possible; train one fold first |

### Practical rules

1. Start with frozen encoders and cached embeddings; unfreeze only if needed.
2. Use bf16 autocast (supported) and gradient checkpointing.
3. Run a 50-patient pilot before any full sweep; record wall-clock and peak VRAM
   (`torch.cuda.max_memory_allocated`) in the run metadata.
4. Contrastive batch size is a scientific variable (RQ3), not just a memory
   setting — log it explicitly.
5. No paid cloud resources without explicit approval.

## 3. Conclusion

All proposed Phase 2–4 work (data pipeline, CLIP-scale and ≤ 9B VLM inference,
2D/2.5D contrastive training, frozen-3D-encoder alignment) is feasible on the
local RTX 3090 **provided VRAM is not held by other applications**. The main
operational risk is GPU contention, not capacity. End-to-end 3D contrastive
pretraining at scale is out of scope without cloud resources.
