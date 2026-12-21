"""Data pipeline: reading, inventory, sequence identification, data contract,
preprocessing, quality assurance, patient-level splitting, model-input views and
annotation-derived text.

Imaging dependencies (SimpleITK, nibabel, pydicom) come from the ``imaging``
extra and are imported lazily by the modules that need them, so
``import prostate_vlm.data`` works without them.
"""
