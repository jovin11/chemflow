
---

<!-- And here’s the deeper architecture doc: -->

<!-- docs/architecture.md -->

# Architecture and Design

This document explains the **design**, **rationale**, and **flow** of the automated cloud-based pipeline for GPU workloads.

![High-level architecture of the pipeline](img/architecture_diagram.png)

---

## 1. Goals

The pipeline is built with these goals in mind:

1. **Reproducibility**  
   - Same code + same data + same image → same results, regardless of session.

2. **Cost efficiency**  
   - Minimise idle GPU time by automating setup and teardown.
   - Shift long-lived state (data, checkpoints) off the GPU instance.

3. **Reusability across projects**  
   - One pipeline pattern that can be reused for multiple models and datasets.

4. **Simplicity and composability**  
   - Use standard tools (Docker, object storage, rclone) instead of complex platforms.

5. **Clear separation of concerns**  
   - Infra concerns (compute, storage, sync) separated from model-specific code.

---

## 2. High-Level Architecture

Conceptually, there are four main components:

1. **Local environment**
   - Where you develop code, inspect results, and kick off syncs.
   - Uses `rclone` to interact with object storage.

2. **Cloud object storage**
   - Central, long-term home for:
     - Datasets
     - Model checkpoints
     - Logs and metrics
     - Final results (plots, tables, etc.)

3. **Cloud GPU instance**
   - Ephemeral compute (e.g. A100 instance).
   - Treated as **stateless**: you assume it can be destroyed at any time.

4. **Docker container**
   - The runtime environment on the GPU instance.
   - Contains:
     - CUDA / drivers support (via base image)
     - Python + DL frameworks
     - CLI tools (rclone, etc.)
     - Project dependencies

### Flow overview

The typical flow is:

1. **Local → Storage**  
   - Stage data and code:  
     `local project folder → cloud storage`

2. **Storage → GPU**  
   - Launch GPU instance, start Docker container.  
   - Inside container: sync from storage to `/workspace`.

3. **Run workload**  
   - Execute training / evaluation scripts inside the container.  
   - Save all outputs back to `/workspace`.

4. **GPU → Storage**  
   - Sync `/workspace` back to storage.

5. **Storage → Local** (optional)  
   - Pull results down for local inspection and archiving.

---

## 3. Stateless Compute, Stateful Storage

A key design principle is:

> **Compute is disposable. Data is not.**

### Stateless compute

- The GPU instance is treated as **ephemeral**:
  - No assumption that any file persists between runs.
  - No manual edits on the instance that you “rely on” later.

- If the instance is terminated:
  - You can recreate the environment from the Docker image.
  - You can recover all needed data from storage.

### Stateful storage

- All important artifacts are stored in object storage:
  - Datasets (raw, preprocessed)
  - Checkpoints and model weights
  - Logs (text logs, metrics files)
  - Figures and analysis outputs

- This makes your work:
  - **Reproducible**: you can re-run from the same starting point.
  - **Shareable**: collaborators can point their pipeline to the same storage.

---

## 4. Containerised Environments

The pipeline uses Docker images to standardise the runtime.

### Generic image

- For lighter workloads:
  - Basic OS, CLI tools, Python, rclone.
  - Can be used for preprocessing and smaller models.

### Advanced image template

- For heavy workloads and complex models (e.g. transformers, custom CUDA):
  - CUDA-enabled deep learning framework (e.g. PyTorch with suitable version).
  - Project-specific dependencies.
  - Optional extras:
    - Compiled GPU kernels (e.g. custom attention ops)
    - Devcontainer configuration for remote VS Code.

Instead of baking model logic into the pipeline itself, you:

- Define a **stable interface**:  
  “Given a Docker image and a command, the pipeline will run it on a GPU with data mounted and synced.”

- Keep **model code in its own project** (e.g. a separate repo for scGPT experiments) that uses this pipeline as infrastructure.

---

## 5. Data Synchronisation with rclone

`rclone` is used as the glue between local, storage, and GPU instance.

### Typical patterns

- **Local → Storage**  
  - Stage data and scripts:  
    `rclone sync ./project remote:bucket/project`

- **Storage → Instance**  
  - Inside the container:  
    `rclone sync remote:bucket/project /workspace`

- **Instance → Storage**  
  - After the run:  
    `rclone sync /workspace remote:bucket/project`

### Why rclone?

- Supports many backends (Azure Blob, S3, GCS, etc.).
- Handles incremental sync.
- Simple command-line interface.
- Easy to script.

The repo provides **template scripts** for these patterns so you don’t have to re-remember commands each time.

---

## 6. Two Configuration Levels

The pipeline supports two conceptual configurations.

### 6.1 Generic configuration

For:

- Preprocessing
- Exploratory analysis
- Moderate-size models

Characteristics:

- Smaller Docker image, fewer dependencies.
- Quicker to build and pull.
- Good default for most day-to-day tasks.

### 6.2 Advanced configuration template

For:

- Large transformer models
- Custom CUDA components
- High memory / compute workloads

Characteristics:

- Heavier Docker image.
- Includes GPU-optimised libraries and model-specific dependencies.
- Designed to be adapted for each heavy workload (e.g. scGPT).

This split lets you:

- Use the **generic image** for most tasks (cheap, simple).
- Only pay the complexity cost of the **advanced image** when necessary.

---

## 7. Separation of Concerns

A core design principle is:

> **Infra is generic; models are guests.**

Practically, this means:

- The pipeline repo focuses on:
  - Spinning up instances
  - Syncing data
  - Running containers
  - Keeping runs reproducible

- Model-specific repos (e.g. a P1/scGPT repo) focus on:
  - Training logic
  - Hyperparameters
  - Evaluation scripts
  - Research-specific analysis

This separation has several benefits:

- **Reusability**:  
  The same pipeline works for multiple models and projects.

- **Maintainability**:  
  Infra changes don’t require editing model code and vice versa.

- **Debuggability**:  
  Easier to tell whether an issue is infra (sync, environment) or model (code, data).

- **Portfolio clarity**:  
  One repo showcases infrastructure skills, another showcases modelling/research.

---

## 8. Typical End-to-End Example (Conceptual)

A full run might look like:

1. **Prepare locally**
   - Put your code and config into `my_project/`.
   - Run `scripts/sync_local_to_cloud.sh` to stage `my_project/` to storage.

2. **Launch GPU instance**
   - Start a GPU VM on your provider (manually or via their CLI).

3. **Start container**
   - Pull or build the chosen Docker image.
   - Run it with a mounted `/workspace` directory.

4. **Sync data inside container**
   - Run `scripts/sync_cloud_to_instance.sh` to pull `my_project/` into `/workspace`.

5. **Run workload**
   - Execute `scripts/run_workload.sh` (e.g. train a model, run evaluation).

6. **Sync results back**
   - Run `scripts/sync_instance_to_cloud.sh` to push updated `my_project/` back.

7. **Inspect locally**
   - On your laptop, sync from storage back down if needed and inspect results.

---

## 9. Future Extensions

Possible future extensions to this baseline:

- Multi-cloud support profiles (Azure, AWS, GCP)
- Hooks for experiment tracking tools (e.g. Weights & Biases)
- Templates for:
  - Multi-node or distributed training
  - HPC / SLURM integration
- More example workloads:
  - Small PyTorch toy example
  - Example scRNA-seq or comp-chem pipelines

---

This architecture is intentionally **simple and opinionated**: it gives you a solid baseline that you can adapt and extend as your projects grow in complexity.
