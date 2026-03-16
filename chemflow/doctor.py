import shutil
import subprocess
from chemflow.settings import get_settings_path

def check_binary(name: str) -> bool:
    return shutil.which(name) is not None

def check_command(command: list[str]) -> tuple[bool, str]:
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=False,
        )
        output = result.stdout.strip() or result.stderr.strip()

        if result.returncode == 0:
            return True, output
        return False, output or "command failed"
    
    except Exception as e:
        return False, str(e)

def check_settings_file() -> bool:
    return get_settings_path().exists()

def check_default_provider(settings) -> bool:
    return bool(settings.providers.default_provider)

def check_ssh_aliases(settings) -> bool:
    return bool(settings.ssh.aliases)

