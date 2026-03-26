import subprocess

'''
Relevant files:
- Dockerfile for installation and rclone conf setup

Process
// [LOCAL] If you made any changes locally, sync to the cloud first. Remove dry-run to sync. (local)
rclone sync ./cloud_files azure1:nsclc1/cloud_files --dry-run -v

//After running the Dockerfile use this again if the command didn't work in the Dockerfile. Manually create the cloud_files folder.
rclone copy azure1:nsclc1/cloud_files /workspace/cloud_files --dry-run -v

//After done with the work on instance, save files to cloud
rclone sync /workspace/cloud_files azure1:nsclc1/cloud_files --dry-run -v

//Finally to get the saved files on cloud to local. You can terminate the instance before doing this as it would take long. (Remove --dry-run if all is well)
rclone sync azure1:nsclc1/cloud_files cloud_files --dry-run -v
'''

def run_rclone_command(operation: str, source: str, dest: str, dry_run: bool = False, verbose: bool = False) -> tuple[bool, str]:
    rclone_commands = [
        "rclone",
        operation,
        source,
        dest,
    ]
    if dry_run:
        rclone_commands.append("--dry-run")
    if verbose:
        rclone_commands.append("-v")
    
    try:
        result = subprocess.run(
            rclone_commands,
            capture_output=True,
            text=True,
            check=False,
        )
        output = result.stdout.strip() or result.stderr.strip()
        if result.returncode == 0:
            return True, output
        return False, output or f"rclone {operation} failed"

    except Exception as e:
        return False, str(e)

def handle_rclone_operation(
    operation: str,
    source_path: str,
    dest_path: str,
    dry_run: bool,
    verbose: bool,
) -> None:
    if dry_run:
        print("Dry run activated! No changes will be made.")
    else:
        print("Executing actual changes...")

    ok, output = run_rclone_command(operation, source_path, dest_path, dry_run, verbose)

    if ok:
        print(f"[OK] rclone {operation} succeeded")
        print(output or "(no output)")
    else:
        print(f"[WARN] rclone {operation} failed")
        print(output or "(no output)")