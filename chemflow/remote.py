import subprocess


def run_ssh_command(host: str, command: str, port: int = 22) -> tuple[bool, str]:
    ssh_cmd = [
        "ssh", 
        "-p", str(port),
        "-o", "BatchMode=yes",
        "-o", "ConnectTimeout=10",
        host, 
        command,
    ]
    try:
        result = subprocess.run(
            ssh_cmd,
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )
        output = result.stdout.strip() or result.stderr.strip()

        if result.returncode == 0:
            return True, output
        
        return False, output or 'command failed'
    
    except subprocess.TimeoutExpired:
        return False, "ssh command timed out"
    except Exception as e:
        return False, str(e)
    