import typer
import yaml
from pathlib import Path

from chemflow.config import ChemFlowJobConfig
from chemflow.settings import get_settings_path, load_settings
from chemflow.runner import run_job

app = typer.Typer(help="ChemFlow CLI")

@app.command()
def version():
    print("chemflow v0.1.0")

@app.command()
def run(config_path: str):
    with open(config_path, "r") as f:
        raw_config = yaml.safe_load(f)

    config = ChemFlowJobConfig(**raw_config)
    run_job(config, raw_config)
    
@app.command()
def doctor():
    print("doctor not implemented yet")

config_app = typer.Typer(help="Inspect ChemFlow settings")
app.add_typer(config_app, name="config")

@config_app.command("path")
def config_path():
    print(get_settings_path())

@config_app.command("show")
def config_show():
    settings = load_settings()
    print(settings.model_dump_json(indent=2))