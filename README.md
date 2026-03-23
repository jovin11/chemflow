<!-- README.md -->

# ChemFlow: Automated Cloud-Based Pipeline for Deep Learning Workloads

**ChemFlow** is a focused multi-cloud GPU devops tool that makes high-performance deep learning setup fast and low-friction: it provisions cloud GPUs, attaches storage, launches prebuilt CUDA/container environments, and runs optimized training stacks such as LoRA/PEFT, DeepSpeed, FlashAttention, and CPU offloading with minimal manual setup. It is not a general reproducibility framework, workflow system, or experiment platform. V1 should stay narrow: multi-cloud instance launch, storage sync, SSH/devcontainer access, optimized training images, compatibility checks, and one-command training launch/teardown.

A modular template for running reproducible GPU workloads on **stateless cloud instances** with **persistent object storage**, **Dockerized environments**, and **automated data sync**.

<!-- Originally built to support large single-cell deep learning models (e.g. scGPT), -->
This pipeline is **model-agnostic** and can be reused for any heavy GPU workflow.


## Overview

This project provides an automated cloud-based pipeline for deep learning tasks that run on remote GPUs. It is designed to:

- Minimize environment setup time
- Reduce GPU idle time and cost
- Ensure reproducibility of workflow specific environment across instances/machines
- Make it easy to reuse the same pattern across different models and projects

The pipeline combines:

> _**Cloud GPU compute**_ (e.g. Lambda Cloud or similar)

> _**Cloud object storage**_ (e.g. Azure Blob, S3, GCS)

> _**Docker**_ for reproducible environments

> _**rclone**_ for efficient, incremental data sync


## Why this exists

Typical cloud GPU usage is:

- Slow to set up
- Easy to break
- Expensive if GPUs sit idle
- Hard to reproduce later

This pipeline is designed to:

- **Shrink setup time** with prebuilt Docker images  
- **Reduce idle GPU cost** by treating GPU instances as disposable  
- **Make experiments reproducible** via containerized environments and object storage  
- **Generalise** across projects: plug in any model as a “guest” workload


## Core ideas

- **Stateless GPU instances**: GPU VMs are treated as disposable; no important data lives on them. Everything needed is pulled at startup; everything produced is pushed back before shutdown.
- **Stateful/Persistent cloud storage**: datasets, checkpoints, and outputs live in object storage (e.g. Azure Blob, S3, GCS).
- **Containerised environments**: Docker images define CUDA, libraries, and tooling.
- **Automated data sync**: `rclone` (or similar) moves data between local ↔ cloud storage ↔ GPU instance.
- **Two configuration levels**:
  - A **generic configuration** setup for lighter GPU tasks.
  - An **advanced configuration** for heavy transformer workloads.

For more detail, see [docs/architecture.md](docs/architecture.md).


## What you can use this for

- Preprocessing and analysis on a remote GPU
- Training / fine-tuning deep learning models
- Running repeatable experiment pipelines for research projects
- Using the **same pattern** across different models and datasets


## Architecture

![High-level architecture of the pipeline](./docs/img/architecture_diagram.png)

#### High-level workflow
1. **Sync data to cloud storage** from your local machine.
2. **Launch a GPU instance** (e.g. A100 on a cloud provider).
3. **Start a Docker container** on the instance using the provided image/template.
4. **Sync data into the container**, run your workload, save outputs.
5. **Sync results back** to storage and optionally down to local.

Each step is scripted so that a full run becomes “configure → launch → run → tear down”.


## Repository layout (proposed)

```text
.
├── docker/
│   ├── Dockerfile.generic           # Minimal image for generic GPU tasks
│   └── Dockerfile.advanced.example  # Template for heavy, model-specific workloads
├── config/
│   ├── rclone.conf.example          # Example rclone config (no secrets)
│   └── devcontainer.example.json    # Example VS Code devcontainer config
├── scripts/
│   ├── sync_local_to_cloud.sh       # Local → cloud storage (template)
│   ├── sync_cloud_to_instance.sh    # Cloud storage → GPU instance
│   ├── sync_instance_to_cloud.sh    # GPU instance → cloud storage
│   └── run_workload.sh              # Example entrypoint inside the container
├── examples/
│   └── generic_workflow/            # Simple end-to-end toy example
└── docs/
    └── architecture.md              # Detailed design + rationale


