# Module 03 — MRI Fundamentals

| Roadmap stage | Estimated time | Prerequisites | Related exercises |
|---|---|---|---|
| [Stage 1: Medical foundations](LEARNING_ROADMAP.md) | ~4 hours | [Module 01](MODULE_01_MEDICAL_IMAGING.md), [Module 02](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md); algebra (exponents, logarithms helpful but explained here) | B3, B4, B5, B6, A6 |

> **Research and education only.** This module explains MRI conceptually so you can work with MRI data. It isn't training in clinical image interpretation.

---

## 1. What are we learning?

- How **magnetic resonance imaging (MRI)** produces a signal: hydrogen protons, the main magnetic field, radio-frequency pulses, and **relaxation**.
- What **T1** and **T2** relaxation are, and how **T1-weighted (T1W)** and **T2-weighted (T2W)** images emphasize them.
- **Diffusion-weighted imaging (DWI)**, **b-values**, and the **apparent diffusion coefficient (ADC)** map, including how to compute ADC yourself.
- **Dynamic contrast-enhanced (DCE)** imaging.
- **Multiparametric MRI (mpMRI)** vs **biparametric MRI (bpMRI)**, and how PI-RADS v2.1 combines sequences.
- MRI as data: **volumes vs slices**, **voxels**, **spacing**, **anisotropy**, **field of view**, and field strength (1.5 T vs 3 T).
- Why the different sequences provide **complementary** information, which is the reason our models may use more than one.

---

## 2. Why does it matter to Prostate-VLM?

- Our image encoders receive T2W, ADC, and high-b-value DWI volumes (PI-CAI provides these; see [Module 9](MODULE_09_MEDICAL_IMAGE_DATASETS.md)). Choosing which sequences to feed a model is a real research decision; exercise A6 is an ablation study on exactly this.
- Radiology text describes findings in MRI language: "hypointense on T2W", "restricted diffusion", "markedly hypointense on ADC". To pair images with text (Track B) you need to know what those phrases mean in the pixels.
- Preprocessing decisions (resampling, intensity normalization, cropping) depend on voxel spacing and on whether a sequence's intensities are quantitative. Getting these wrong silently ruins experiments.

---

## 3. Prerequisite knowledge

| Concept | What you need |
|---|---|
| Magnets | Magnets have north and south poles. Small magnets tend to align with a strong external field. |
| Waves and frequency | Frequency = cycles per second, measured in hertz (Hz). 1 MHz = 1,000,000 Hz. Radio stations broadcast in the MHz range. |
| Exponential decay | Something that loses the same *fraction* per unit time, like radioactive decay: $e^{-t/\tau}$. |
| Natural logarithm | $\ln$ undoes $e^{x}$: if $y = e^{x}$ then $x = \ln y$. |
| Anatomy | Prostate zones from [Module 02](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md). |

---

## 4. Conceptual explanation

### 4.1 How MRI makes a signal

**Intuition:** Picture billions of tiny spinning compass needles (hydrogen protons in water and fat). A giant magnet lines them up. A radio pulse knocks them out of line. As they swing back, they "ring" like struck bells and broadcast a faint radio signal. Different tissues ring for different lengths of time, and that difference creates the image.

**Technical definition:**

1. **Main magnetic field (B₀).** The scanner's magnet, typically **1.5 tesla (T)** or **3 T** (tens of thousands of times Earth's field). Hydrogen nuclei (single protons) behave like tiny magnets. In B₀, slightly more of them align with the field than against it, creating a small **net magnetization** along B₀.
2. **Precession and resonance.** The protons precess (wobble) around B₀ at the **Larmor frequency**, f = γ̄ · B₀. Here γ̄ ≈ 42.58 MHz per tesla for hydrogen, so f ≈ 63.9 MHz at 1.5 T and ≈ 127.7 MHz at 3 T.
3. **Radio-frequency (RF) pulse.** A pulse at exactly this frequency (resonance) tips the net magnetization away from B₀.
4. **Relaxation.** After the pulse, the magnetization returns to equilibrium in two ways (section 4.2). While it does, it induces a radio signal in receiver coils.
5. **Spatial encoding and reconstruction.** Extra magnetic **gradients** make the frequency and phase depend on position, so the computer can work out *where* each signal came from and reconstruct an image.

**In Prostate-VLM:** You'll never simulate MRI physics, but you'll constantly use its consequences. Each voxel's value depends on the tissue *and* on the scanner settings. That is why the same prostate looks different on different sequences and on different scanners.

> **Simplification alert:** Real MRI involves quantum spin physics, k-space sampling, coil sensitivity, and many sequence types. This classical "compass needle" picture is enough to understand image contrast.

### 4.2 T1 and T2 relaxation

**Intuition:** After the knock, two things happen at different speeds. (1) The needles gradually re-align with the big magnet: **T1 recovery**. (2) The needles were spinning in sync after the pulse and quickly fall out of step with each other, so their combined signal fades: **T2 decay**.

**Technical definition:**

| Process | What changes | Time constant | Typical behaviour |
|---|---|---|---|
| **T1 relaxation** (longitudinal recovery) | Magnetization regrows along B₀ | T1: time to recover ~63% | Fat: short T1. Water/fluid: long T1. |
| **T2 relaxation** (transverse decay) | Signal in the perpendicular plane decays as spins dephase | T2: time to decay to ~37% | Fluid: long T2. Fibrous tissue, muscle: short T2. |

For any tissue, T2 is shorter than (or equal to) T1. Both depend on the field strength and on the tissue's microscopic environment, such as how free its water molecules are.

**In Prostate-VLM:** The normal PZ is rich in fluid-filled glands, so it has a long T2 and is **bright on T2W**. Cancer replaces those glands with densely packed cells, which shortens T2, so it is **darker (hypointense) on T2W**.

### 4.3 Weighting: TR and TE

The scanner operator controls two timing parameters:

- **TR (repetition time):** time between successive RF excitations.
- **TE (echo time):** time between the excitation and the signal measurement.

| Image type | TR | TE | What it emphasizes | Fluid appears | Fat appears |
|---|---|---|---|---|---|
| **T1-weighted (T1W)** | Short | Short | T1 differences | Dark | Bright |
| **T2-weighted (T2W)** | Long | Long | T2 differences | **Bright** | Intermediate–bright |

**Optional math (simplified spin-echo signal):**

$$S \approx \rho \cdot \left(1 - e^{-TR/T1}\right) \cdot e^{-TE/T2}$$

| Symbol | Meaning |
|---|---|
| S | Measured signal (brightness), arbitrary units |
| ρ | Proton density (how many hydrogen nuclei are present) |
| TR, TE | Repetition and echo times set by the operator (ms) |
| T1, T2 | Tissue relaxation times (ms) |
| e | Euler's number ≈ 2.718 |

**Worked example (why fluid is bright on T2W):** With a long TR, the first bracket is close to 1 for both tissues, so compare only $e^{-TE/T2}$ at TE = 100 ms. Use rough, illustrative T2 values of fluid ≈ 2000 ms and muscle ≈ 50 ms:

- Fluid: $e^{-100/2000} = e^{-0.05} \approx 0.95$
- Muscle: $e^{-100/50} = e^{-2} \approx 0.14$

Fluid keeps ~95% of its signal; muscle keeps ~14%. So fluid is much brighter.

> **Simplification alert:** Real relaxation times vary with field strength and tissue, and modern sequences (fast/turbo spin echo, gradient echo) have more complex signal equations. The direction of the effect is what matters here.

### 4.4 Diffusion-weighted imaging (DWI)

**Intuition:** Put a drop of ink in a glass of water and it spreads out; put it in a sponge packed with cells and it can barely move. DWI measures how far water molecules wander during a few tens of milliseconds.

**Technical definition:** DWI adds strong **diffusion-sensitizing gradients** to the sequence. Water molecules that move (diffuse) during the measurement lose signal; molecules that are **restricted** keep their signal. The strength of this sensitization is the **b-value**, in **s/mm²**:

- b = 0: no diffusion weighting (looks roughly like a T2W image).
- Higher b (e.g. 800, 1400, 2000 s/mm²): freely moving water loses more and more signal.

Cancer is usually densely cellular, which leaves less space between cells for water to move. Its signal therefore **stays bright on high-b-value DWI** while normal tissue fades.

**In Prostate-VLM:** PI-CAI provides a high-b-value DWI image for each case (`hbv`, per PI-CAI documentation). PI-RADS v2.1 recommends that the high-b image be at least 1400 s/mm² ([Turkbey et al., 2019](https://doi.org/10.1016/j.eururo.2019.02.033)).

### 4.5 The ADC map

**Intuition:** A DWI image mixes two things: how much signal the tissue had to begin with (its T2 brightness) *and* how fast it lost signal to diffusion. The ADC map separates out the second part. It answers: "How freely does water move here?"

**Technical definition:** For each voxel, the signal falls roughly exponentially with b:

$$S_b = S_0 \cdot e^{-b \cdot \text{ADC}}$$

Rearranged for two b-values (b₁ < b₂):

$$\text{ADC} = \frac{\ln\left(S_{b_1} / S_{b_2}\right)}{b_2 - b_1}$$

| Symbol | Meaning | Unit |
|---|---|---|
| $S_{b}$ | Signal measured with b-value b | arbitrary |
| $S_0$ | Signal with no diffusion weighting | arbitrary |
| $b_1, b_2$ | Two b-values used | s/mm² |
| ADC | Apparent diffusion coefficient | mm²/s (often reported as ×10⁻⁶ mm²/s, i.e. µm²/s) |
| ln | Natural logarithm | — |

**Worked example** (b₁ = 0, b₂ = 800 s/mm²):

| Tissue | $S_0$ | $S_{800}$ | Ratio | ln(ratio) | ADC = ln(ratio)/800 |
|---|---|---|---|---|---|
| Normal PZ | 1000 | 278 | 3.60 | 1.280 | 0.00160 mm²/s = **1600 ×10⁻⁶ mm²/s** |
| Suspicious lesion | 1000 | 549 | 1.82 | 0.600 | 0.00075 mm²/s = **750 ×10⁻⁶ mm²/s** |

The lesion *kept more signal* at b = 800 (549 vs 278), so it is **bright on DWI**. Its computed ADC is **low**, so it is **dark on the ADC map**. "Bright on high-b DWI and dark on ADC" is the classic **restricted diffusion** pattern.

The same calculation in Python:

```python
import numpy as np

b0, b800 = 0.0, 800.0          # b-values in s/mm^2
S0_pz,  S800_pz  = 1000.0, 278.0   # signal (arbitrary units), normal peripheral zone
S0_les, S800_les = 1000.0, 549.0   # signal, suspicious lesion

def adc(s_low, s_high, b_low, b_high):
    """ADC in mm^2/s from two diffusion-weighted signals."""
    return np.log(s_low / s_high) / (b_high - b_low)

for name, s0, sb in [("PZ", S0_pz, S800_pz), ("lesion", S0_les, S800_les)]:
    value = adc(s0, sb, b0, b800)
    print(f"{name:7s} ADC = {value:.6f} mm^2/s = {value * 1e6:.0f} x 10^-6 mm^2/s")
```

```text
PZ      ADC = 0.001600 mm^2/s = 1600 x 10^-6 mm^2/s
lesion  ADC = 0.000750 mm^2/s = 750 x 10^-6 mm^2/s
```

**In Prostate-VLM:** ADC is **quantitative**: it has a physical unit and is more comparable across scanners than T2W brightness, which is in arbitrary units. This affects preprocessing. A T2W image usually needs per-image intensity normalization; ADC values may be kept in their physical scale or normalized more carefully. The values in the example (and in the synthetic phantom) are illustrative. Real ADC values vary with scanner, b-values, and patient, and PI-RADS scoring is primarily visual rather than based on a single ADC cut-off.

> **Simplification alert:** Real diffusion is not perfectly mono-exponential, scanners often use more than two b-values, and very high b-value images are sometimes *calculated* (extrapolated) instead of acquired. The word "apparent" in ADC signals that it is a simplified model of complex tissue.

### 4.6 Why DWI and ADC are needed together: T2 shine-through

A tissue with a very long T2 (for example fluid) starts with a huge $S_0$. It may still look bright on a DWI image even though its water moves freely. This is called **T2 shine-through**. The ADC map removes the $S_0$ effect: a true restriction is **bright on high-b DWI *and* dark on ADC**. This is one concrete reason why sequences are *complementary*.

### 4.7 Dynamic contrast-enhanced (DCE) MRI

**Intuition:** Inject a dye and film how quickly it arrives. Tumours often grow leaky new blood vessels, so the dye shows up there early.

**Technical definition:** A **gadolinium-based contrast agent** is injected intravenously. Fast T1W images are acquired repeatedly (every few seconds) for several minutes. Gadolinium shortens T1, so tissue that receives contrast becomes brighter. **Early, focal enhancement** compared with surrounding tissue is suspicious. Derived maps such as **Ktrans** (a pharmacokinetic transfer constant) summarize the curves. Ktrans is provided in the PROSTATEx dataset.

**In Prostate-VLM:** PI-CAI is **biparametric**, so it has no DCE. PROSTATEx includes DCE and Ktrans.

### 4.8 T1W in prostate MRI

T1W images show little contrast *inside* the prostate. Their main roles are detecting **post-biopsy haemorrhage** (blood is bright on T1W and can look dark on T2W, mimicking cancer) and assessing lymph nodes and bones.

---

## 5. Technical explanation

### 5.1 Multiparametric vs biparametric MRI

| Protocol | Sequences | Contrast injection? | Notes |
|---|---|---|---|
| **mpMRI** (multiparametric) | T2W + DWI/ADC + DCE (+ T1W) | Yes | Standard protocol in PI-RADS v2.1 |
| **bpMRI** (biparametric) | T2W + DWI/ADC (+ T1W) | No | Shorter and cheaper, no contrast. Actively studied; **PI-CAI is bpMRI** |

### 5.2 What each sequence shows in the prostate

| Sequence | Best for | Normal PZ | Normal TZ | Typical csPCa |
|---|---|---|---|---|
| T2W | Anatomy, zones, TZ lesions | Bright (high signal) | Intermediate, heterogeneous (BPH nodules) | Dark (hypointense), often ill-defined |
| High-b DWI | Detecting restricted diffusion | Dark | Dark–intermediate | **Bright** |
| ADC map | Quantifying diffusion | Bright (high ADC) | Intermediate | **Dark** (low ADC) |
| DCE | Early enhancement (supporting role) | Gradual enhancement | Variable | Early focal enhancement |
| T1W | Haemorrhage, nodes, bones | Uniform intermediate | Uniform intermediate | Not visible |

### 5.3 Typical acquisition properties

PI-RADS v2.1 gives technical recommendations (paraphrased, see [Turkbey et al., 2019](https://doi.org/10.1016/j.eururo.2019.02.033)):

| Sequence | Slice thickness | In-plane resolution | Other |
|---|---|---|---|
| T2W (axial, plus at least one other plane) | 3 mm, no gap | ≤ 0.7 mm × ≤ 0.4 mm | Highest-resolution sequence |
| DWI | ≤ 4 mm, no gap | ≤ 2.5 mm | ADC from a low b (0–100) and a high b (800–1000); separate high-b image ≥ 1400 s/mm² |
| DCE | 3 mm | ≤ 2 mm | Repeated every few seconds |

**Consequence for data science:** T2W, DWI, and ADC of the same patient usually have **different voxel grids** (different shape and spacing). To stack them as input channels, a pipeline must **resample** them onto a common grid, which is a planned preprocessing step in this project ([Module 12](MODULE_12_PROJECT_ARCHITECTURE.md)).

### 5.4 MRI as data: volumes, slices, voxels, spacing

**Intuition:** A volume is a loaf of sliced bread. Each slice is a 2D image, and each slice has a thickness.

**Technical definition:**

| Term | Meaning |
|---|---|
| **Volume** | A 3D array of numbers covering a region of the body |
| **Slice** | One 2D cross-section of the volume (axial = horizontal, sagittal = side view, coronal = front view) |
| **Voxel** | "Volume pixel": one element of the 3D array; represents a small box of tissue |
| **Spacing** | Physical size of a voxel along each axis, in mm (e.g. 3.0 × 0.5 × 0.5 mm) |
| **Anisotropic** | Spacing differs between axes, typically thick slices with fine in-plane resolution |
| **Field of view (FOV)** | Physical extent covered: number of voxels × spacing along each axis |
| **Orientation/origin** | Where the volume sits in physical (patient) space; stored in file metadata (Module 9) |

**Physical size from array shape:** physical extent (mm) = shape × spacing.

Using the synthetic phantom:

```python
import numpy as np

case = np.load("data/synthetic_onboarding/volumes/SYN-0003.npz")
t2w, adc, zones = case["t2w"], case["adc"], case["zone_mask"]
spacing = case["spacing"]                      # (slice, row, col) in mm

print("array shape (D, H, W):", t2w.shape)
print("voxel spacing (mm):   ", spacing)
print("physical extent (mm): ", np.array(t2w.shape) * spacing)
print("voxel volume (mL):    ", np.prod(spacing) / 1000)

lesion = case["lesion_mask"].astype(bool)
for label, mask in [("PZ", zones == 1), ("TZ", zones == 2), ("lesion", lesion)]:
    if mask.any():
        print(f"{label:6s} mean T2W = {t2w[mask].mean():6.0f}  mean ADC = {adc[mask].mean():6.0f}")
```

```text
array shape (D, H, W): (16, 64, 64)
voxel spacing (mm):    [3. 1. 1.]
physical extent (mm):  [48. 64. 64.]
voxel volume (mL):     0.003
PZ     mean T2W =    672  mean ADC =   1592
TZ     mean T2W =    387  mean ADC =   1149
lesion mean T2W =    219  mean ADC =    751
```

(Generate the data first with `python docs/onboarding/exercises/synthetic_prostate.py --out data/synthetic_onboarding`. Exact values depend on the seed. `SYN-0003` has a lesion with the default seed.)

**Axis-order warning:** NumPy arrays from this phantom, and arrays from SimpleITK's `GetArrayFromImage`, are ordered **(z, y, x)** = (slice, row, column). SimpleITK's `GetSpacing()` and NIfTI headers list spacing in **(x, y, z)** order. Mixing them up is one of the most common bugs in medical imaging code. Exercise **B4** practises this.

### 5.5 PI-RADS v2.1: how sequences are combined

PI-RADS assigns each lesion a category from 1 to 5 ([Module 02](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md#54-pi-rads-the-imaging-suspicion-score-overview)). Which sequence decides the category depends on the zone:

| Zone | **Dominant** sequence | Role of the other sequences (simplified) |
|---|---|---|
| **Peripheral zone** | **DWI/ADC** | A positive DCE can upgrade a DWI score of 3 to an overall PI-RADS 4. |
| **Transition zone** | **T2W** | DWI can upgrade: a T2W score of 2 with DWI ≥ 4 becomes 3; a T2W score of 3 with DWI = 5 becomes 4. DCE does not change TZ scores. |

Size also matters. For example, in the PZ the distinction between categories 4 and 5 depends on whether the lesion is at least 1.5 cm or shows extraprostatic extension.

> **Simplification alert:** The full PI-RADS v2.1 rules include detailed descriptions for each score of each sequence, and radiologist agreement is imperfect (especially for PI-RADS 3). You don't need to score cases yourself, but you should understand *why* the dominant sequence differs by zone. In the PZ, DWI is most informative because normal PZ is bright on T2W and diffusion restriction stands out. In the TZ, BPH nodules often restrict diffusion too, so shape and margins on T2W are more informative.

### 5.6 Field strength: 1.5 T vs 3 T

| | 1.5 T | 3 T |
|---|---|---|
| Signal-to-noise ratio (SNR) | Baseline | Higher (theoretically up to ~2×), can be traded for resolution or speed |
| Artifacts | Fewer susceptibility artifacts | More susceptibility and other artifacts (e.g. near air in the rectum, hip implants) |
| Prostate use | Acceptable with good technique | Common; PROSTATEx and Prostate158 used 3 T scanners |

A model trained on one field strength or vendor may perform worse on another. This is a **domain shift**, discussed in [Module 10](MODULE_10_RESEARCH_METHODOLOGY.md).

### 5.7 Why sequences are complementary: summary

1. **T2W** gives anatomy and zones; cancer is dark but so are many benign findings (BPH nodules, inflammation, haemorrhage).
2. **High-b DWI** makes restricted diffusion visible, but T2 shine-through can mislead.
3. **ADC** quantifies diffusion and removes T2 shine-through, but at lower resolution.
4. **DCE** adds perfusion information (mpMRI only).
5. A finding that is suspicious on *several* sequences is more convincing than one suspicious on only one. Radiologists combine them, and multi-channel models can in principle learn to as well.

---

## 6. Real project example

### 6.1 Simulating DWI from the phantom's ADC map

The synthetic phantom stores T2W and ADC but no DWI images. You can *simulate* DWI at different b-values using $S_b = S_0 e^{-b \cdot \text{ADC}}$:

```python
import matplotlib.pyplot as plt
import numpy as np

case = np.load("data/synthetic_onboarding/volumes/SYN-0003.npz")
adc_mm2_s = case["adc"] * 1e-6           # convert from 10^-6 mm^2/s to mm^2/s
k = int(np.argmax(case["lesion_mask"].sum(axis=(1, 2))))   # slice with most lesion

S0 = 1000.0                               # same b=0 signal everywhere (simplification)
images = {f"DWI b={b}": S0 * np.exp(-b * adc_mm2_s[k]) for b in (0, 800, 1400)}
images["ADC map"] = case["adc"][k]

fig, axes = plt.subplots(1, 4, figsize=(12, 3))
for ax, (title, img) in zip(axes, images.items()):
    vmax = S0 if title.startswith("DWI") else None   # same scale for all DWI panels
    ax.imshow(img, cmap="gray", vmin=0, vmax=vmax)
    ax.set_title(title)
    ax.axis("off")
plt.tight_layout()
plt.savefig("dwi_vs_adc.png", dpi=100)

lesion = case["lesion_mask"][k].astype(bool)
pz = case["zone_mask"][k] == 1
for b in (0, 800, 1400):
    s = S0 * np.exp(-b * adc_mm2_s[k])
    print(f"b={b:4d}: mean signal lesion={s[lesion].mean():6.1f}  PZ={s[pz].mean():6.1f}")
```

```text
b=   0: mean signal lesion=1000.0  PZ=1000.0
b= 800: mean signal lesion= 546.0  PZ= 294.8
b=1400: mean signal lesion= 346.9  PZ= 121.5
```

What you should see: at b = 0 there is no contrast at all, because we set S₀ equal everywhere. As b increases, the PZ fades much faster than the lesion, so the lesion becomes relatively **brighter** on DWI while it is **darker** on ADC. (The figure is saved as `dwi_vs_adc.png` in your working directory. It contains only synthetic data, but avoid committing generated images anyway.)

**Extension:** Replace `S0 = 1000.0` with `S0 = case["t2w"][k]`, which makes S₀ T2-dependent. The lesion, being dark on T2W, no longer stands out as clearly on DWI. That is the mirror image of T2 shine-through, and it shows why ADC is computed.

### 6.2 What the phantom gets right and wrong

| Concept | Real prostate MRI | Synthetic phantom ([`synthetic_prostate.py`](exercises/synthetic_prostate.py)) |
|---|---|---|
| Volume layout | 3D, (slices, rows, cols) | Same: (16, 64, 64) |
| Anisotropic spacing | e.g. ~3 mm slices, sub-millimetre in-plane | (3.0, 1.0, 1.0) mm, coarser in-plane |
| T2W intensity | Arbitrary units, scanner-dependent | Arbitrary units with a random global scale per case (imitates scanner variation) |
| ADC | Quantitative (mm²/s) | Values in ×10⁻⁶ mm²/s, ordered lesion < TZ < PZ < fluid, no random scaling |
| Zones | PZ, TZ, CZ, AFMS, complex shapes | PZ and TZ ellipsoids only |
| Lesions | Varied shape, ill-defined margins, mimics | Perfect ellipsoid, always dark on T2W and ADC |
| Sequences on different grids | Yes, need resampling | No, all arrays share one grid |
| Noise and artifacts | Rician noise, motion, bias field, susceptibility | Smoothed Gaussian noise only |
| DWI / DCE | Present (DCE only in mpMRI) | Absent (DWI can be simulated, see 6.1) |

A model that does well on the phantom has proved only that your *code* works, not that the *method* works on patients.

---

## 7. Visual explanation

### 7.1 From magnet to image

```mermaid
flowchart LR
    A["B0 magnet aligns<br/>hydrogen protons"] --> B["RF pulse at Larmor<br/>frequency tips them"]
    B --> C["Relaxation:<br/>T1 recovery, T2 decay"]
    C --> D["Radio signal in<br/>receiver coils"]
    D --> E["Gradients encode position;<br/>computer reconstructs"]
    E --> F["3D volume<br/>(voxels with values)"]
```
*Caption: Image contrast is created at the relaxation step; TR, TE, and b-value choices decide which tissue property dominates.*

### 7.2 Multiparametric MRI sequences

```mermaid
flowchart TD
    EXAM["Prostate MRI examination"] --> T2["T2W<br/>anatomy, zones<br/>dominant for TZ"]
    EXAM --> DWI["DWI at several b-values"]
    DWI --> HB["High-b DWI (>= 1400)<br/>restriction looks bright"]
    DWI --> ADC["ADC map (computed)<br/>restriction looks dark<br/>dominant for PZ"]
    EXAM --> DCE["DCE (mpMRI only)<br/>early enhancement<br/>can upgrade PZ score 3 to 4"]
    EXAM --> T1["T1W<br/>haemorrhage, nodes"]
    T2 --> PIRADS["Radiologist combines -> PI-RADS 1-5"]
    HB --> PIRADS
    ADC --> PIRADS
    DCE --> PIRADS
    classDef bp fill:#e8f1fb,stroke:#3b6ea8;
    class T2,HB,ADC bp;
```
*Caption: The highlighted sequences form biparametric MRI (PI-CAI's T2W, ADC, and high-b DWI). DCE is what turns bpMRI into mpMRI.*

### 7.3 Appearance cheat sheet

```text
                    T2W          high-b DWI      ADC map
 Normal PZ          bright       dark            bright
 Normal TZ          medium/mixed dark-medium     medium
 Typical csPCa      DARK         BRIGHT          DARK
 Fluid (bladder)    very bright  dark            very bright
 Post-biopsy blood  dark         variable        variable   (bright on T1W!)
```
*Caption: csPCa is the classic "dark–bright–dark" pattern across T2W, high-b DWI, and ADC; haemorrhage is one of its mimics.*

---

## 8. Common misconceptions

| Misconception | Reality |
|---|---|
| "T2W brightness is a measurement like temperature." | T2W intensities are arbitrary units that depend on scanner, coil, and settings. Normalize per image before comparing. |
| "Bright on DWI always means restricted diffusion." | T2 shine-through can make tissue bright on DWI. Check that it is also dark on ADC. |
| "ADC is the same as DWI." | DWI images are acquired signals; ADC is a *computed* map from at least two b-values. |
| "A volume's slices are independent images." | Neighbouring slices show nearly the same anatomy. Treating them as independent samples causes data leakage ([Module 9](MODULE_09_MEDICAL_IMAGE_DATASETS.md), exercise I7). |
| "All sequences of one patient line up voxel-by-voxel." | They usually have different grids and may be slightly misaligned by patient motion. Resampling and sometimes registration are needed. |
| "Array index (i, j, k) equals physical position in mm." | You must multiply by spacing and use origin/direction from the file header. Axis order differs between libraries. |
| "3 T is always better." | 3 T gives more signal but also more artifacts; image quality depends on the whole protocol. |
| "bpMRI is just incomplete mpMRI." | bpMRI is a deliberate, actively researched protocol choice (no contrast, faster). PI-CAI is built on it. |

---

## 9. Hands-on exercise

### In-module activities (60–90 minutes)

1. **ADC by hand.** A voxel has S₀ = 900 and S₁₀₀₀ = 300 (b in s/mm²). Compute its ADC in mm²/s and in ×10⁻⁶ mm²/s. Is it more likely restricted or free diffusion compared with the worked example?
2. **Run section 5.4** on any synthetic case. Compute the physical size of the volume and the volume of the gland in mL: `gland_mask.sum() * voxel volume`. Compare with `prostate_volume_ml` in `metadata.csv`.
3. **Run section 6.1** and then the extension. Write 3–4 sentences explaining what changed and why.

### Related exercises in [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md)

- **B3**: display T2W, ADC, and mask overlay side by side.
- **B4**: dimensions, spacing, and physical size, including NIfTI/MHA axis order.
- **B5**: intensity histograms of PZ, TZ, and lesion on ADC.
- **B6**: written explanation of T2W vs ADC (the capstone for this module).
- **A6** (later): ablation study comparing a model with T2W only vs T2W + ADC.

---

## 10. Knowledge check

Quick self-check:

1. Why is a typical csPCa dark on ADC but bright on high-b-value DWI?
2. Why is DWI/ADC the dominant sequence for the PZ but T2W for the TZ?
3. A T2W volume has shape (24, 384, 384) and spacing (3.0, 0.5, 0.5) mm. What physical region does it cover?

Full question set: [Knowledge checks → Module 03](KNOWLEDGE_CHECKS.md#module-03)

---

## 11. Further reading

| Resource | What to learn from it |
|---|---|
| [NIBIB: Magnetic Resonance Imaging (MRI)](https://www.nibib.nih.gov/science-education/science-topics/magnetic-resonance-imaging-mri) | Accessible review of MRI physics and safety. Start here. |
| [Questions and Answers in MRI (mriquestions.com)](https://mriquestions.com/index.html) | Clear, illustrated answers to almost any MRI physics question (T1, T2, TR/TE, diffusion, b-values). Use it as a reference. |
| [Turkbey et al., 2019: PI-RADS v2.1](https://doi.org/10.1016/j.eururo.2019.02.033) | The official PI-RADS v2.1 update (technical parameters and scoring rules). Read the scoring sections with your mentor. |
| [ACR: PI-RADS](https://www.acr.org/Clinical-Resources/Clinical-Tools-and-Reference/Reporting-and-Data-Systems/PI-RADS) | Official PI-RADS documents and lexicon. |
| [Radiopaedia: PI-RADS](https://radiopaedia.org/articles/pi-rads-1) | Concise summary of PI-RADS with example images. |
| [Radiopaedia: Zonal anatomy of the prostate](https://radiopaedia.org/articles/zonal-anatomy-of-the-prostate) | How zones appear on T2W MRI. |
| [SimpleITK Notebooks](https://simpleitk.org/SimpleITK-Notebooks/) | Hands-on notebooks on images, spacing, origin, and direction (preview for Module 4). |

---

## 12. Completion criteria

You have completed this module when you can:

- [ ] Explain in your own words how MRI produces a signal (B₀, RF pulse, relaxation).
- [ ] Distinguish T1 from T2 relaxation and T1W from T2W images, including how fluid appears on each.
- [ ] Compute an ADC value from two b-values by hand and in Python, with correct units.
- [ ] Explain restricted diffusion and T2 shine-through.
- [ ] State the dominant PI-RADS sequence for the PZ and TZ, and the role of DCE.
- [ ] Explain mpMRI vs bpMRI and say which one PI-CAI uses.
- [ ] Compute the physical extent of a volume from its shape and spacing, and explain anisotropy.
- [ ] List at least four ways the synthetic phantom differs from real MRI.
- [ ] Complete exercise **B6** and score at least 4/5 on the Module 03 multiple-choice questions in [KNOWLEDGE_CHECKS.md](KNOWLEDGE_CHECKS.md#module-03).

---

← Previous: [Module 02 — Prostate Anatomy and Cancer](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md) | [Roadmap](LEARNING_ROADMAP.md) | Next: [Module 04 — Python and PyTorch](MODULE_04_PYTHON_AND_PYTORCH.md) →
