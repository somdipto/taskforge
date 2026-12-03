"""Repo snapshot and patch helpers."""
import os
import shutil
import tempfile

TEXT_EXT = {".py", ".md", ".txt", ".toml", ".ini", ".cfg", ".json", ".yaml", ".yml"}
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", "node_modules", ".venv", "venv"}


def snapshot_files(root: str, max_bytes_per_file: int = 20000) -> dict:
    """Return {relpath: content} for text files under root."""
    out = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in sorted(filenames):
            ext = os.path.splitext(fn)[1]
            if ext not in TEXT_EXT:
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root)
            with open(full, "r", errors="replace") as f:
                out[rel] = f.read()[:max_bytes_per_file]
    return out


def render_tree(files: dict) -> str:
    return "\n".join(sorted(files))


def copy_repo(root: str) -> str:
    tmp = tempfile.mkdtemp(prefix="taskforge_")
    dst = os.path.join(tmp, "repo")
    shutil.copytree(root, dst, ignore=shutil.ignore_patterns(*SKIP_DIRS, "*.pyc"))
    return dst


def apply_changes(repo_root: str, changes: dict) -> list:
    """Write {relpath: content} into repo_root. Returns written paths."""
    written = []
    for rel, content in changes.items():
        rel = rel.lstrip("/")
        if ".." in rel.split("/"):
            raise ValueError(f"unsafe path: {rel}")
        full = os.path.join(repo_root, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w") as f:
            f.write(content)
        written.append(rel)
    return written
