# AI Internal-Cheat Detection (AIICD)

AI Internal-Cheat Detection, or AIICD for short, is an experimental machine-learning detection module for FiveM internal cheat behavior. It collects short windows of in-game cursor movement telemetry from a FiveM resource, engineers motion features on the server side, and scores those features through a local FastAPI inference service backed by a Temporal CNN plus XGBoost classifier.

AIICD began as an experimental ML detection module inside a formerly private FiveM anti-cheat project for Sentinel Anticheat by CaroNet Systems. This repository is the cleaned standalone open-source release intended for experienced server developers, ML/security reviewers, and contributors who want to inspect, run, and extend the approach.

[![AIICD proof of concept](https://img.youtube.com/vi/IW2F3-T43bk/maxresdefault.jpg)](https://youtu.be/IW2F3-T43bk)

## Status

AIICD is usable but experimental.

It is not a drag-and-drop anti-cheat, not a complete security product, and not a promise of perfect cheat prevention. The project is best treated as a research-backed detection component that can be evaluated, tuned, and integrated by someone who already understands FiveM resources, server-side enforcement, telemetry collection, and the operational risk of false positives.

## Who This Is For

- Experienced FiveM server developers who can run a custom resource and local inference service.
- ML or security reviewers who want to inspect a practical internal-cheat detection experiment.
- Contributors interested in telemetry engineering, model evaluation, adversarial limitations, and FiveM security tooling.

This is not intended for first-time server owners or one-click production deployment.

## How It Works

1. The FiveM client resource samples cursor position over short windows while testing or collection mode is enabled.
2. The server resource receives each sample window and builds raw motion, speed, angle, click, and summary features.
3. For detection testing, the server posts the feature map to the local AIICD inference service.
4. The FastAPI service builds the model input, runs the Temporal CNN embedding model and XGBoost classifier, and returns `prob_cheat` plus a binary label.
5. High-confidence detections can be written as `.snticd` log files and, when explicitly configured, forwarded to an external notification sink.

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the full data flow.

## Runtime Components

### FiveM Resource

The FiveM resource lives in `resource/`.

Important client commands:

- `aiDataToggle [menu]`: toggles labeled data collection for `eulen`, `redengine`, or `none`.
- `aiTesting`: toggles detection testing mode and sends feature windows for scoring.

The resource is intended for controlled testing and integration work. Review the Lua source before enabling any enforcement behavior on a real server.

### Inference Service

The Python service lives in `main.py` and exposes:

- `GET /status`: returns service status.
- `POST /score`: scores one feature map.
- `POST /score/multiple`: scores multiple player feature maps.

By default, the service binds to `127.0.0.1:8001`.

## Installation

Use Conda for the Python environment. The exact Python and PyTorch build may depend on your platform and whether you want CPU or GPU acceleration.

```bash
conda create -n aiicd python=3.11
conda activate aiicd
pip install -r requirements.txt
```

Then start the inference service:

```bash
python main.py
```

Check that it is online:

```bash
curl http://127.0.0.1:8001/status
```

## FiveM Setup

1. Copy or symlink `resource/` into your FiveM server resources folder.
2. Ensure the resource is started in your server config.
3. Start the Python inference service on the same host or update the resource to call the correct inference URL.
4. Use the client console commands in a controlled testing session.

This repository intentionally assumes you know how to install and debug custom FiveM resources. Production operators should review the server-side enforcement logic, model threshold, telemetry collection behavior, and logging behavior before using AIICD outside a test environment.

## Configuration Notes

Current local inference URL:

```text
http://127.0.0.1:8001
```

Optional Discord notifications should be treated as disabled unless explicitly configured by the operator. Do not commit real webhook URLs. A production or public deployment should wire notification behavior through an environment variable such as:

```text
AIICD_DISCORD_WEBHOOK_URL=
```

If the variable is unset, notification forwarding should remain disabled.

## Model Artifacts

The supported runtime model is the top-level `model/` directory:

- `model/temporal_cnn.pt`
- `model/xgb_on_cnn_embedding.pkl`
- `model/metadata.pkl`
- `model/version.txt`

`model/archive/` contains historical model snapshots for review and reproducibility context. The archive is not the supported runtime target.

Because the current model artifacts are small, keeping them in this repository is reasonable for now. If the project starts shipping larger models, datasets, evaluation bundles, or multiple release checkpoints, moving model artifacts to Hugging Face and keeping only download instructions or release metadata in Git would be cleaner.

See [docs/MODEL_CARD.md](docs/MODEL_CARD.md) for model details and limitations.

## Logs And Data

AIICD can write `.snticd` detection logs. These logs may contain player-linked telemetry and should be treated as sensitive operational data.

Generated logs, decoded samples, CSV exports, and local training data should not be committed to the public repository unless they have been intentionally sanitized.

## Limitations

- Internal cheat behavior is adversarial and can change.
- The current model is based on cursor/motion patterns, not privileged proof of cheating.
- False positives and false negatives are possible.
- Click data is limited because some internal menus prevent normal click capture.
- Thresholds and enforcement behavior require local review before real deployment.
- This project should be one signal in a broader defense-in-depth strategy, not the sole basis for permanent punishment.

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [Model Card](docs/MODEL_CARD.md)
- [Open Source Release Notes](docs/OPEN_SOURCE_RELEASE_NOTES.md)
- [Design Reasoning](REASONING.md)
- [Contributing](CONTRIBUTING.md)
- [AI Disclaimer](DISCLAIMER.md)

## Disclaimer

AIICD is an edited public version of work that originated inside a formerly private Sentinel Anticheat / CaroNet Systems project. The public repository is scoped to the cleaned AI internal-cheat detection experiment and does not imply that all private infrastructure, development history, or operational anti-cheat code has been published.

Legitimate reviewers, organizations, or recruiters may contact the maintainer if they need context about the original private project history.

## License

This project is released under the MIT License. See [LICENSE](LICENSE).
