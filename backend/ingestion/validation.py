
"""Validate uploaded documents before ingestion."""

import hashlib
from pathlib import PurePosixPath

from backend.parsing.extractors import SUPPORTED_FORMATS


MAX_FILE_SIZE_BYTES = 20 * 1024 * 1024


def validate_uploaded_file(
    file_bytes: bytes,
    file_name: str,
    relative_path: str | None = None,
) -> dict:
    """Validate a file and return its basic ingestion metadata."""

    if not file_bytes:
        raise ValueError("The uploaded file is empty.")

    file_size = len(file_bytes)

    if file_size > MAX_FILE_SIZE_BYTES:
        raise ValueError("File exceeds the 20 MB upload limit.")

    extension = PurePosixPath(file_name).suffix.lower()

    if extension not in SUPPORTED_FORMATS:
        raise ValueError(f"Unsupported file format: {extension}")

    # Normalise folder separators and reject unsafe relative paths.
    path_value = (relative_path or file_name).replace("\\", "/")
    path = PurePosixPath(path_value)

    if path.is_absolute() or ".." in path.parts:
        raise ValueError("Invalid document path.")

    if not path.name or "\x00" in path_value:
        raise ValueError("Invalid document name.")

    file_hash = hashlib.sha256(file_bytes).hexdigest()

    return {
        "file_name": path.name,
        "relative_path": str(path),
        "file_type": extension.lstrip("."),
        "file_size": file_size,
        "file_hash": file_hash,
    }
