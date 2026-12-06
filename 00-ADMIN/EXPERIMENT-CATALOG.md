# Experiment Catalog

This is the authoritative catalog. Research status and implementation status are separate; computational validation and listening evaluation are reported independently.

| Experiment ID | Name | Research category | Status | Description | Implementation status | Experiment directory |
|---|---|---|---|---|---|---|
| EXP-001 | Seed-Controlled Sample Permutation | Deterministic audio transformation / discrete-time signals | IN-PROGRESS | Reorders all individual samples with a seeded permutation while preserving the sample multiset and exact inverse reconstruction. | IMPLEMENTED; reference tests and computational checks pass. Listening not performed. | [EXP-001](../01-EXPERIMENTS/EXP-001-Sample-Permutation/README.md) |
| EXP-002 | The Four-Cusped Hypocycloid (Astroid) | Plane curves / nonlinear transfer functions | PROPOSED | Characterize astroid-derived transfer functions as candidate static waveshapers. | No implementation; measurement and listening pending. | [EXP-002](../01-EXPERIMENTS/EXP-002-Astroid/README.md) |
| EXP-003 | Sliding Vector Magnitude | Nonlinear DSP / discrete-time signal transformation | PROPOSED | Investigate a sliding Euclidean magnitude over consecutive audio samples. | No implementation; measurement and listening pending. | [EXP-003](../01-EXPERIMENTS/EXP-003-Sliding-Vector-Magnitude/README.md) |
| EXP-004 | Combinatorial Audio Assembler | Generative audio / combinatorics / stochastic systems | IN-PROGRESS | Select unique fixed-duration chunks from compatible recordings, permute their order, and concatenate them. | Python reference implemented; 14 synthetic tests and a reproducibility demo pass. Real-recording and listening evaluation pending. | [EXP-004](../01-EXPERIMENTS/EXP-004-Combinatorial-Audio-Assembler/README.md) |
