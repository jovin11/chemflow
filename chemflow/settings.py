from pydantic import BaseModel, Field
from pathlib import Path
import yaml

'''
Machine/user/global config such as:
ssh aliases
storage remotes
provider defaults
default workspace paths
default provider
'''

DEFAULT_SETTINGS_PATH = Path.home() / ".config" / "chemflow" / "config.yaml"

class SSHSettings(BaseModel):
    aliases: dict[str, str] = Field(default_factory=dict)

class StorageRemoteSettings(BaseModel):
    blob_remote: str | None = None
    default_container: str | None = None

class ProviderDefaults(BaseModel):
    default_provider: str | None = None
    default_instance_name: str | None = None

class ChemFlowSettings(BaseModel):
    ssh: SSHSettings = Field(default_factory=SSHSettings)
    storage: StorageRemoteSettings = Field(default_factory=StorageRemoteSettings)
    providers: ProviderDefaults = Field(default_factory=ProviderDefaults)


# settings loader utilities (helper functions)

def get_settings_path() -> Path:
    return DEFAULT_SETTINGS_PATH

def load_settings(path: Path | None = None) -> ChemFlowSettings:
    settings_path = path or get_settings_path()
    if not settings_path.exists():
        return ChemFlowSettings()

    with open(settings_path, "r") as f:
        raw = yaml.safe_load(f) or {}

    return ChemFlowSettings(**raw)