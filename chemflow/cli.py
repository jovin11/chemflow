import typer
import yaml
from pathlib import Path
from chemflow.config import ChemFlowJobConfig
from chemflow.settings import get_settings_path, load_settings
from chemflow.runner import run_job
from chemflow.doctor import check_binary, check_command, check_default_provider, check_settings_file, check_ssh_aliases
from chemflow.remote import run_ssh_command
from chemflow.bootstrap import get_bootstrap_script_path, run_remote_script
from chemflow.rclone import handle_rclone_operation

__version__ = "0.1.0" 

# --------------------------------------------------------------
app = typer.Typer(help="ChemFlow CLI")

@app.command()
def version():
    print(f"ChemFlow Version: v{__version__}")

# runner.py
@app.command()
def run(config_path: Path):
    with open(config_path, "r") as f:
        raw_config = yaml.safe_load(f) or {}

    config = ChemFlowJobConfig(**raw_config)
    run_dir = run_job(config, raw_config)
    print(f"Run complete: {run_dir}")

# doctor.py
@app.command()
def doctor():
    version_commands = {
        "docker": ["docker", "--version"],
        "rclone": ["rclone", "version"],
        "ssh": ["ssh", "-V"],
        "git": ["git", "--version"],
    }
    try:
        settings = load_settings()

        for tool, command in version_commands.items():
            if check_binary(tool):
                ok, output = check_command(command)
                first_line = output.splitlines()[0] if output else ""
                if ok:
                    print(f"[OK] {tool}: {first_line}")
                else:
                    print(f"[WARN] {tool} installed but check failed; {first_line}")
            else:
                print(f"[WARN] {tool} is not installed")
        
        if check_settings_file():
            print(f'[OK] settings file found')
        else:
            print(f"[WARN] settings file not found")
            print(f"[INFO] settings path: {get_settings_path()}")

        if check_default_provider(settings):
            print(f'[OK] default provider is set')
        else:
            print(f"[WARN] default provider is not set")

        if check_ssh_aliases(settings):
            print("[OK] ssh aliases found")
        else:
            print("[WARN] no ssh aliases configured")
    
    except Exception as e:
        print(f'[Error] {e}')

# sync.py
@app.command(help="Mirror source data to destination")
def sync(
    source_path: str,
    dest_path: str,
    dry_run: bool = typer.Option(False, "--dry-run", help="Simulate the command."),
    verbose: bool = typer.Option(False, "-v", help='Show output verbose.')
):
    handle_rclone_operation("sync", source_path, dest_path, dry_run, verbose)


@app.command(help="Copy source data to destination without deleting extras")
def copy(
    source_path: str,
    dest_path: str,
    dry_run: bool = typer.Option(False, "--dry-run", help="Simulate the command."),
    verbose: bool = typer.Option(False, "-v", help='Show output verbose.')
):
    handle_rclone_operation("copy", source_path, dest_path, dry_run, verbose)
    


# --------------------------------------------------------------
# config.py
config_app = typer.Typer(help="Inspect ChemFlow settings.")
app.add_typer(config_app, name="config")

@config_app.command("path")
def config_path():
    print(get_settings_path())

@config_app.command("show")
def config_show():
    settings = load_settings()
    print(settings.model_dump_json(indent=2))

# --------------------------------------------------------------
# remote.py
remote_app = typer.Typer(help="Run commands on remote machines.")
app.add_typer(remote_app, name="remote")

@remote_app.command("exec")
def remote_exec(
    host: str, 
    command: str, 
    port: int = typer.Option(22, "--port", "-p"),
):
    ok, output = run_ssh_command(host, command, port)
    if ok:
        print('[OK] remote command succeeded')
        print(output or "(no output)")
    else:
        print('[WARN] remote command failed')
        print(output or "(no output)")

# --------------------------------------------------------------
# bootstrap.py
# chemflow bootstrap apply generic --host <host>
# '...' in typer.Option() means the host option is required
bootstrap_app = typer.Typer(help="Apply remote setup configuration.")
app.add_typer(bootstrap_app, name="bootstrap")

@bootstrap_app.command("apply")
def bootstrap_apply(
    profile: str,
    host: str = typer.Option(..., "--host"), 
    port: int = typer.Option(22, "--port", "-p"),
):
    try:
        script_path = get_bootstrap_script_path(profile)
        ok, output = run_remote_script(host, script_path, port)
        if ok:
            print('[OK] bootstrap command succeeded')
            print(output or "(no output)")
        else:
            print('[WARN] bootstrap command failed')
            print(output or "(no output)")
    except Exception as e:
        print(f"[ERROR] {e}")

# --------------------------------------------------------------
