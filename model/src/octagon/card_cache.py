"""One local, replaceable snapshot of fitted models and pre-card fighter history."""

from __future__ import annotations

import hashlib
import logging
import os
import pickle
import sys
import tempfile
from importlib.metadata import version
from pathlib import Path

import joblib


def cache_key(inputs) -> bytes:
    digest = hashlib.sha256(pickle.dumps(inputs, protocol=5))
    root = Path(__file__).parent
    for path in sorted(root.rglob("*.py")):
        digest.update(path.relative_to(root).as_posix().encode())
        digest.update(path.read_bytes())
    digest.update(repr(sys.version_info[:3]).encode())
    for package in ("numpy", "pandas", "lightgbm", "scikit-learn", "joblib"):
        digest.update(version(package).encode())
    return digest.digest()


def load_or_fit(path: Path, key: bytes, fit):
    """Readers see either complete snapshot during concurrent refits."""
    try:
        with path.open("rb") as stream:
            if stream.read(len(key)) == key:
                return joblib.load(stream)
    except (OSError, EOFError, ValueError, pickle.UnpicklingError):
        pass
    result = fit()
    pending = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            pending = Path(stream.name)
            stream.write(key)
            joblib.dump(result, stream, compress=1)
        os.replace(pending, path)
    except OSError as exc:
        logging.getLogger(__name__).warning("Could not save pre-card cache at %s: %s", path, exc)
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)
    return result
