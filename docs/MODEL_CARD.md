# Model Card

## Model Name

AI Internal-Cheat Detection (AIICD)

Current runtime model version: `0.0.8`

## Intended Use

AIICD is intended to score short windows of FiveM cursor movement telemetry for signs that may correlate with internal cheat menu usage.

The model is intended for:

- Controlled anti-cheat experimentation.
- ML/security review.
- Contributor research into behavioral detection.
- Local server-side evaluation by experienced FiveM developers.

The model is not intended to be the sole basis for irreversible punishment.

## Model Inputs

The model consumes a feature map generated from a short cursor movement window.

Input categories include:

- Raw cursor positions.
- Click indicators, when available.
- Delta movement values.
- Speed and jerk.
- Directional features.
- Angular change features.
- Motion masks.
- Click timing summaries.
- Aggregate movement statistics.

`model/metadata.pkl` defines the engineered feature columns and sequence length expected by the runtime.

## Model Outputs

The inference service returns:

```json
{
  "prob_cheat": 0.0,
  "label": 0
}
```

`prob_cheat` is the model score. `label` is the binary decision after applying the configured threshold.

## Architecture

AIICD uses a hybrid model path:

- A Temporal CNN processes the raw movement sequence and produces an embedding.
- An XGBoost classifier scores the CNN embedding together with engineered features.

This keeps the runtime model compact while combining learned temporal behavior with hand-engineered motion statistics.

## Supported Runtime Artifacts

The supported runtime artifacts are:

- `model/temporal_cnn.pt`
- `model/xgb_on_cnn_embedding.pkl`
- `model/metadata.pkl`
- `model/version.txt`

`model/archive/` contains historical model snapshots. These are useful for review or comparison, but they are not the supported runtime target.

## Limitations

- Internal cheat behavior is adversarial and can change.
- Cursor movement is an indirect behavioral signal, not proof of cheating.
- False positives and false negatives are possible.
- Click capture is limited because some internal menus intercept clicks, hence why we made the detections click-agnostic.
- The model may not generalize across all servers, player populations, hardware, sensitivity settings, or cheat versions.
- Operators should evaluate thresholds against local data before taking enforcement action.

## Operational Guidance

Recommended use:

- Log and review detections before enabling any automatic enforcement.
- Compare results against known clean and known test cases.
- Keep player-linked telemetry private.
- Track model version and threshold alongside detection logs.
- Revisit the threshold after collecting local data.

Not recommended:

- Permanent bans from a single score without review.
- Sending telemetry to third-party systems without disclosure and operator intent.
- Treating archived checkpoints as production releases.
- Advertising AIICD as complete cheat prevention.

## Dataset

The dataset for the latest model (v0.0.8) is made from approximately 3,000 eight-second sequences of mouse movement.

The dataset is not included in this release. That limits full external reproducibility of the current checkpoint, so reviewers should treat the shipped artifacts as inspectable runtime models rather than a fully reproducible training package.

Contributors may propose sanitized data, evaluation notes, or reproducible fixtures through issues or pull requests. Do not submit real player telemetry or private operational logs unless they have been explicitly sanitized and are safe to publish.
