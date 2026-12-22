# git_config.py
# Reads GitHub credentials from Drive, configures git, and clones the repo
# into the Colab VM. Run this once per session after mounting Drive.
#
# Tracked in the repo (code/scripts/git_config.py) so fixes apply to every
# Colab session automatically — bootstrapped from a fresh VM (before the
# repo is even cloned) via the small Drive-side loader snippet that fetches
# this file over the GitHub API and execs it.
#
# After this runs, the following is available in the notebook namespace:
#   dir_repo  — path to the cloned repo on the VM (/content/tfm_mtg)
#
# To clone a different branch, edit the `branch` variable below.

from __future__ import annotations

import os
import subprocess
from pathlib import Path

# Ensure the process has a valid cwd before any subprocess call — if a
# previous run's `rm -rf dir_repo` deleted the directory this kernel was
# sitting in, every subprocess (even `git config`) fails with
# "fatal: Unable to read current working directory".
os.chdir("/content")

# ---------------------------------------------------------------------------
# Read credentials from Drive secrets
# ---------------------------------------------------------------------------
secrets_dir = Path('/content/drive/MyDrive/.secrets')

token_file = 'github_pat_my_code.txt'
with open(secrets_dir / token_file) as f:
    token = f.read().strip()

with open(secrets_dir / 'github_user.txt') as f:
    user = f.read().strip()

with open(secrets_dir / 'github_email.txt') as f:
    email = f.read().strip()

# ---------------------------------------------------------------------------
# Configure git
# ---------------------------------------------------------------------------
subprocess.run(['git', 'config', '--global', 'user.email', email], check=True)
subprocess.run(['git', 'config', '--global', 'user.name',  user],  check=True)

# Store the token via git's credential store instead of embedding it in the
# clone URL. A plaintext token in a subprocess argument list would otherwise
# leak into the notebook output if the clone ever fails (CalledProcessError
# prints the full command it ran).
subprocess.run(['git', 'config', '--global', 'credential.helper', 'store'], check=True)
credentials_path = Path.home() / '.git-credentials'
credentials_path.write_text(f'https://{user}:{token}@github.com\n')
credentials_path.chmod(0o600)

# ---------------------------------------------------------------------------
# Clone repo into Colab VM
# ---------------------------------------------------------------------------
org      = 'fsansegundo'  # edit when work moves to a different org 
repo     = 'An-Illustrated-Guide-To-AI-Agents'  # edit when work moves to a different repo
branch   = 'booknotes'  # edit when work moves to a different branch
dir_repo = f'/content/{repo}'

clone_url = f'https://github.com/{org}/{repo}.git'

subprocess.run(['rm', '-rf', dir_repo], check=True)
subprocess.run(['git', 'clone', '-b', branch, clone_url, dir_repo], check=True)

# ---------------------------------------------------------------------------
# Confirm
# ---------------------------------------------------------------------------
print(f'Repo cloned to: {dir_repo}')

