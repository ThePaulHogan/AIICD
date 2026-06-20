# Contributing

Thank you for considering a contribution to AI Internal-Cheat Detection (AIICD).

AIICD is a usable but experimental ML detection project for experienced FiveM developers, ML reviewers, and security-minded contributors. Contributions are most helpful when they make the project safer, clearer, easier to evaluate, or more reproducible.

## Good Contribution Areas

- Documentation improvements grounded in the actual code.
- Safer configuration for optional integrations.
- Smoke tests for Python model loading and API behavior.
- Lua validation and FiveM resource cleanup.
- Model evaluation notes and reproducible metrics.
- Sanitized sample requests and fixtures.
- Improvements to feature engineering clarity.
- Better handling of generated logs and training artifacts.

## Project Boundaries

Please keep the project honest:

- Do not add real webhook URLs, private endpoints, or credentials.
- Do not commit unsanitized player data.
- Do not turn optional integrations on by default.
- Do not make enforcement more aggressive without documenting false-positive risk.

## Development Setup

Create a Conda environment and install dependencies:

```bash
conda create -n aiicd python=3.11
conda activate aiicd
pip install -r requirements.txt
```

Start the inference service:

```bash
python main.py
```

Check status:

```bash
curl http://127.0.0.1:8001/status
```

## Documentation Standards

Documentation should be useful to experienced operators and reviewers. Prefer direct, technical explanations over marketing language.

Good docs should answer:

- What does this component do?
- What does it not do?
- What has to be configured by the operator?
- What data is produced?
- What risks or limitations remain?

## Model And Data Contributions

Do not submit real player telemetry unless it is explicitly sanitized and safe to publish.

Model-related contributions should explain:

- What data was used.
- How labels were generated.
- What changed in feature extraction or training.
- What metrics improved or regressed.
- What false-positive risks remain.

## Pull Request Checklist

Before opening a pull request:

- Run Python syntax or smoke checks when touching Python.
- Validate Lua syntax when touching the FiveM resource.
- Update docs when changing runtime behavior.
- Keep webhook URLs and private data out of commits.
- Explain operational impact clearly.

## Code Of Conduct

Participation in this project is covered by [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
