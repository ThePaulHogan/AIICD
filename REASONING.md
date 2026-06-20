# Design Reasoning

This document captures important design choices and tradeoffs in AI Internal-Cheat Detection (AIICD). It is intentionally practical: the project is experimental, but the reasoning should be clear enough for reviewers and contributors to understand why the current approach exists.

## Why Cursor Movement

Internal cheat menus often affect the way a player interacts with the game client. Cursor movement during menu interaction can expose patterns that differ from normal player behavior, especially when sampled over a short window and converted into motion features such as speed, directional changes, reversals, jerk, and angle deltas.

AIICD focuses on those behavioral signals because they can be captured from a FiveM resource without requiring invasive client inspection.

## Why Clicks Are Removed

Clicks are not treated as a fully reliable signal. Many internal menus for FiveM can block or intercept click input before it reaches the normal path, so click capture may be missing or incomplete.

That limitation was discovered during the original experiment and is one reason the model relies more heavily on mouse movement and engineered motion features than on click events alone.

## Why Use Engineered Features Plus A Neural Embedding

The model path combines two styles of signal:

- A Temporal CNN learns an embedding from the raw sampled sequence.
- An XGBoost classifier uses that embedding alongside engineered motion features.

This hybrid design keeps the model small and inspectable while still allowing it to learn temporal movement patterns that are hard to summarize with a single hand-written feature.

## Why The Inference Service Runs Locally

The FiveM resource posts feature maps to a local FastAPI service. Local inference keeps the experiment easier to inspect, avoids relying on a private hosted backend, and gives server operators control over how scoring is run.

For a production-grade deployment, the operator should review transport security, access controls, rate limits, and whether inference should remain localhost-only.

## Why This Is Experimental

AIICD is not proof of cheating by itself. It is a detection signal. Real anti-cheat operations need review workflows, corroborating evidence, appeal processes, and careful threshold tuning.

The current repository is intentionally positioned as usable but experimental because internal cheat behavior is adversarial, model performance can drift, and server environments differ.

## Contributor Guidance

Good contributions should improve one of these areas:

- Safer configuration and deployment.
- More transparent model evaluation.
- Improved model performance
- Better feature extraction and test coverage.
- Cleaner sample data tooling.
- Clearer documentation of false-positive and false-negative risks.
- Optional integrations that remain disabled unless explicitly configured.
