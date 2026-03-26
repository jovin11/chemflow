<!-- README.md -->

# ChemFlow

**ChemFlow** is a CLI tool for making cloud GPU workflows faster to set up and easier to repeat.

It automates the painful parts of my research workflow around remote GPU instances:
- checking local tooling
- running remote commands over SSH
- applying repeatable bootstrap/setup scripts
- syncing data between local storage, cloud object storage, and remote machines using `rclone`

## Why this exists
Using disposable cloud GPU instances is powerful, but the setup process is often:
- slow
- repetitive
- easy to break
- expensive when GPUs sit idle during environment preparation

ChemFlow exists to reduce that friction by turning repeated setup steps into a reusable CLI workflow.

## Current MVP scope
ChemFlow currently supports:

- **`doctor`** — check local readiness (`docker`, `rclone`, `ssh`, `git`, settings)
- **`remote exec`** — run commands on a remote machine over SSH
- **`bootstrap apply`** — apply reusable remote setup profiles such as `generic`
- **`sync`** — run `rclone sync`
- **`copy`** — run `rclone copy`

This can support a practical workflow where:
1. a cloud GPU instance is created manually
2. ChemFlow prepares the instance
3. data is synced in/out efficiently
4. interactive work continues through SSH / VS Code / notebooks

## Core ideas
- **Disposable GPU instances**  
  Treat remote GPU machines as temporary compute, not permanent state.

- **Persistent object storage**  
  Keep datasets, checkpoints, and outputs in cloud storage rather than on the instance.

- **Containerised environments**  
  Use Docker to make environment setup faster and more repeatable.

- **Scripted bootstrap**  
  Capture repeated remote setup steps in reusable bash profiles.

- **Simple CLI primitives**  
  Build a small set of reliable commands rather than an overcomplicated platform.


## Architecture
![High-level architecture of the pipeline](./docs/img/architecture_diagram.png)

This diagram shows the workflow ChemFlow is designed to support: local storage, object storage, remote GPU compute, and containerised environments connected through scripted sync/setup steps.

## Example workflow

```bash
chemflow doctor
chemflow remote exec <host> "pwd"
chemflow bootstrap apply generic --host <host>
chemflow sync ./<local_dir> <remote>:<storage_namespace>/<target_dir> --dry-run -v
chemflow copy <remote>:<storage_namespace>/<source_dir> /<destination_dir> --dry-run -v
```

## Installation

```bash
pip install -e .
```

Then verify the CLI:

```bash
chemflow version
chemflow doctor
```

## Configuration

ChemFlow uses two config layers:

- **Global settings**: machine/user defaults stored at
```~/.config/chemflow/config.yaml```

- **Job config**: per-run YAML files used by commands like ```chemflow run```

You can inspect the current settings path with:
```bash
chemflow config path
chemflow config show
```

## Repository layout
```text
.
├── chemflow/
│   ├── cli.py
│   ├── config.py
│   ├── settings.py
│   ├── doctor.py
│   ├── remote.py
│   ├── bootstrap.py
│   ├── rclone.py
│   ├── runner.py
│   ├── provenance.py
│   └── bootstrap/
│       └── generic.sh
├── docs/
│   ├── architecture.md
│   └── img/
│       └── architecture_diagram.png
├── examples/
├── tests/
├── README.md
└── pyproject.toml
```

## Roadmap
Planned extensions, driven by real research workflow needs:
- richer bootstrap profiles
- Docker-specific helpers
- stronger remote setup automation
- cloud-provider integration where useful
- more specialized profiles for heavy DL environments

# Status
ChemFlow is an actively evolving research infrastructure tool.
Its development is driven by real cloud-based deep learning workflow requirements.
