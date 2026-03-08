import subprocess
from datetime import datetime

'''
ChemFlow is supposed to make runs traceable, not just executable.

So provenance.py starts that by recording:
- time (When was this run done)
- code version (from which code commit)

Later you can extend it with:
hostname
docker image tag/digest
GPU info
branch name
dirty/uncommitted changes flag
...
'''

def now_iso() -> str:
    return datetime.now().isoformat()

def get_git_commit() -> str | None:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()
    except Exception:
        return None