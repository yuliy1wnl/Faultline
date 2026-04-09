import subprocess
import tempfile
import os

def clone_repo(github_url: str) -> str:
    tmp_dir = tempfile.mkdtemp()
    subprocess.run(
        ["git", "clone", "--depth=1", github_url, tmp_dir],
        check=True,
        capture_output=True
    )
    return tmp_dir
if __name__ == "__main__":
    path = clone_repo("https://github.com/tiangolo/fastapi")
    print(f"Cloned to: {path}")