from pathlib import Path
import subprocess

def get_bootstrap_script_path(profile: str) -> Path:
    bootstrap_dir = Path(__file__).parent / "bootstrap"
       
    if profile == 'generic':
        script_path = bootstrap_dir / 'generic.sh'
    else:
        raise ValueError(f"Unknown bootstrap profile: {profile}")
    
    if not script_path.exists():
        raise FileNotFoundError(f"Bootstrap script not found: {script_path}")

    return script_path
    
def run_remote_script(host: str, script_path: Path, port: int=22) -> tuple[bool, str]:
    sh_content = script_path.read_text()

    ssh_cmd = [
        "ssh", 
        "-p", str(port), 
        "-o", "BatchMode=yes",
        "-o", "ConnectTimeout=10",
        host,
        "bash -s",
    ]

    try:
        result = subprocess.run(
                ssh_cmd,
                input=sh_content,
                capture_output=True,
                text=True,
                check=False,
                timeout=30,
        )
        output = result.stdout.strip() or result.stderr.strip()

        if result.returncode == 0:
            return True, output
        return False, output or "script execution failed"
    
    except subprocess.TimeoutExpired:
        return False, "script command execution timed out"
    except Exception as e:
        return False, str(e)
