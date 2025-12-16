#!/usr/bin/env python3
import sys
import shutil
from pathlib import Path
from huggingface_hub import HfApi, snapshot_download

def split_path(p):
    """Split a dataset/repo path into repo_id and subpath within the repo."""
    parts = p.split("/")
    return "/".join(parts[:2]), "/".join(parts[2:]) if len(parts) > 2 else None

# --- arguments ---
src, dst, *rest = sys.argv[1:]
ext = rest[0].lstrip(".") if rest else None

src_repo, src_sub = split_path(src)
dst_repo, _ = split_path(dst)

# --- cache directory in script root ---
SCRIPT_DIR = Path(__file__).resolve().parent
CACHE_DIR = SCRIPT_DIR / "hf_cache"
CACHE_DIR.mkdir(exist_ok=True)

# --- Build allow patterns for snapshot_download ---
allow_patterns = None
if src_sub and ext:
    # Pattern for files with extension under the subdirectory
    allow_patterns = [f"{src_sub}/*.{ext}"]
elif src_sub:
    # Pattern for all files under the subdirectory
    allow_patterns = [f"{src_sub}/*"]
elif ext:
    # Pattern for all files with extension in the repo
    allow_patterns = [f"*.{ext}"]

if allow_patterns:
    print(f"Filtering files with patterns: {allow_patterns}")

# --- Download files from source dataset ---
local_path = snapshot_download(
    repo_id=src_repo,
    repo_type="dataset",
    allow_patterns=allow_patterns,
    local_dir=str(CACHE_DIR),
    # Note: local_dir_use_symlinks is deprecated and ignored[citation:2][citation:10]
)

print(f"Files downloaded to: {local_path}")

# --- Prepare folder for upload ---
upload_path = Path(local_path)

# If we specified a subpath (src_sub), the files should already be in that structure
# because snapshot_download preserves the repository structure when local_dir is used[citation:2][citation:10]
if src_sub:
    # The downloaded files should be in the subdirectory
    expected_path = upload_path / src_sub
    if expected_path.exists():
        upload_path = expected_path
        print(f"Found subdirectory: {upload_path}")
    else:
        # Check if files were downloaded directly
        print(f"Subdirectory '{src_sub}' not found in download. Using root directory.")
else:
    print("No subdirectory specified. Using downloaded root directory.")

# --- Verify there are files to upload ---
# List all files in the upload directory
files_to_upload = list(upload_path.rglob("*"))
# Filter out directories
files_to_upload = [f for f in files_to_upload if f.is_file()]

if not files_to_upload:
    print(f"ERROR: No files found at {upload_path}")
    print("Please check the following:")
    print(f"1. Verify the dataset exists: https://huggingface.co/datasets/{src_repo}")
    print(f"2. Verify the path '{src_sub}' exists in the dataset")
    if ext:
        print(f"3. Verify there are .{ext} files at that location")
    sys.exit(1)

print(f"Found {len(files_to_upload)} files to upload")

# --- Upload to destination dataset ---
api = HfApi()
print(f"Uploading files to {dst_repo}...")

try:
    api.upload_folder(
        folder_path=str(upload_path),
        repo_id=dst_repo,
        repo_type="dataset",
        commit_message=f"Transfer from {src}"
    )
    print(f"Success! Files transferred from {src} to {dst}")
except Exception as e:
    print(f"Upload failed: {e}")
    sys.exit(1)