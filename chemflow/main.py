import sys
import yaml

from chemflow.config import ChemFlowConfig
from chemflow.runner import (
    make_run_id,
    create_run_dir,
    save_config_snapshot,
    write_run_json,
    run_local_command,
    run_local_docker_command,
)
from chemflow.provenance import now_iso


def main(config_path: str) -> None:
    with open(config_path, "r") as f:
        raw_config = yaml.safe_load(f)

    config = ChemFlowConfig(**raw_config)

    run_id = make_run_id(config.run.name)
    run_dir = create_run_dir(run_id)

    save_config_snapshot(run_dir, raw_config)

    started_at = now_iso()
    exit_code = None
    status = "failed"

    try:
        if config.exec.mode != "local":
            raise NotImplementedError("Only local mode is supported for now.")
        
        if config.docker.enabled:
            if not config.docker.image:
                raise ValueError("Docker is enabled but no image was provided.")
            
            exit_code = run_local_docker_command(
                command=config.run.command,
                workdir=config.run.workdir,
                run_dir=run_dir,
                image=config.docker.image,
                container_workdir=config.docker.container_workdir,
            )
        else:
            exit_code = run_local_command(
                command=config.run.command,
                workdir=config.run.workdir,
                run_dir=run_dir,
            )

        status = "success" if exit_code == 0 else "failed"
        
    finally:
        finished_at = now_iso()
        write_run_json(
            run_dir,
            status=status,
            command=config.run.command,
            started_at=started_at,
            finished_at=finished_at,
            exit_code=exit_code,
        )

    print(f"Run complete: {run_dir}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python -m chemflow.main <config.yaml>")
    main(sys.argv[1])