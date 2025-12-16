# Hugging Face Dataset Streaming Transfer


This script **streams files one-by-one** between Hugging Face dataset repositories.


Unlike `snapshot_download`, this script:
- Downloads a single file
- Uploads it immediately
- Deletes the local copy
- Moves on to the next file


This keeps disk usage low and avoids downloading entire datasets at once.


## Requirements
- Python 3.8+
- Hugging Face account
- Logged in locally:
```bash
huggingface-cli login
```


## Installation
```bash
pip install -r requirements.txt
```


## Usage
```bash
python hf_transfer.py SOURCE_DATASET DEST_DATASET [FILE_EXT]
```


### Arguments
- `SOURCE_DATASET`: `user/dataset` or `user/dataset/subfolder`
- `DEST_DATASET`: `user/dataset` (must already exist)
- `FILE_EXT` (optional): file extension to transfer (e.g. `jsonl`)


### Examples
Stream all files:
```bash
python hf_transfer.py myuser/old_ds myuser/new_ds
```


Stream only JSONL files:
```bash
python hf_transfer.py myuser/old_ds myuser/new_ds jsonl
```


Stream from subfolder:
```bash
python hf_transfer.py myuser/old_ds/books myuser/new_ds jsonl
```


## Behavior
- Files are uploaded with the same relative path
- Existing files in destination may be overwritten
- Transfer is sequential and memory-safe


## License
MIT
"""