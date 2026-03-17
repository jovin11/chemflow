import typer
import yaml
from pathlib import Path
from chemflow.config import ChemFlowJobConfig
from chemflow.settings import get_settings_path, load_settings
from chemflow.runner import run_job
from chemflow.doctor import check_binary, check_command, check_default_provider, check_settings_file, check_ssh_aliases
from chemflow.remote import run_ssh_command


__version__ = "0.1.0" 

app = typer.Typer(help="ChemFlow CLI")

@app.command()
def version():
    print(f"ChemFlow Version: v{__version__}")


@app.command()
def run(config_path: Path):
    with open(config_path, "r") as f:
        raw_config = yaml.safe_load(f) or {}

    config = ChemFlowJobConfig(**raw_config)
    run_dir = run_job(config, raw_config)
    print(f"Run complete: {run_dir}")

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

# --------------------------------------------------------------
# config.py
config_app = typer.Typer(help="Inspect ChemFlow settings")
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
remote_app = typer.Typer(help="Run commands on remote machines")
app.add_typer(remote_app, name="remote")

@remote_app.command("exec")
def exec_command(host: str, command: str, port: int = 22):
    
    try:
        ok, output = run_ssh_command(host, command, port)
        if ok:
            print('[OK] remote command succeeded')
            print(output)
        else:
            print('[WARN] remote command failed')
            print(output)

    except Exception as e:
        print(f'[Error] {e}')