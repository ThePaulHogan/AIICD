# Open Source Release Notes

AI Internal-Cheat Detection (AIICD) is a cleaned standalone open-source release of an experimental ML detection module that began inside a formerly private FiveM anti-cheat project for Sentinel Anticheat by CaroNet Systems.

The public release is scoped to the AI internal-cheat detection experiment:

- FiveM telemetry collection resource.
- Feature engineering logic.
- Local Python inference service.
- Current compact model artifacts.
- Supporting documentation for review and contribution.

## What This Release Is

This release is intended to make the AIICD experiment inspectable and useful to experienced developers and reviewers.

It is:

- A working experimental detection component.
- A reference for FiveM behavioral telemetry collection.
- A compact ML inference example using Temporal CNN embeddings and XGBoost.
- A cleaned public artifact suitable for technical review.

## What This Release Is Not

This release is not:

- A complete commercial anti-cheat.
- A drag-and-drop FiveM resource for inexperienced operators.
- A guarantee of cheat prevention.
- A publication of all private Sentinel Anticheat or CaroNet Systems infrastructure.
- A substitute for human review, appeals, and defense-in-depth security operations.

## Provenance

AIICD originated as part of a formerly private anti-cheat/security project. This repository is an edited public version with a narrower scope and public-safe positioning.

The public commit history may not reflect the full private development history. Legitimate reviewers, organizations, or recruiters may contact the maintainer if they need context about the original project history.

## Model Artifacts

The top-level `model/` directory is the supported runtime model package for this release.

`model/archive/` contains historical model snapshots. These are included as an archive, not as the supported runtime target.
