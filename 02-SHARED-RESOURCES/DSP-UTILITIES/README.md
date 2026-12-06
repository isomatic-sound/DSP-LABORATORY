# DSP Utilities

Small deterministic utilities shared by more than one experiment.

## PCG32

[`pcg32.py`](pcg32.py) is the canonical PCG-XSH-RR 64/32 implementation used by EXP-001 and EXP-004. It preserves the established initialization procedure, stream 54 default, 32-bit output, and rejection-based unbiased bounded integers. Experiment-specific selection and permutation algorithms remain in their own experiment directories.
