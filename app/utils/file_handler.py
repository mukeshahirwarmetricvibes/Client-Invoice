"""
File handling utilities - upload validation, storage, and cleanup.
"""

import os
import uuid
import aiofiles
from pathlib import Path
from fastapi import UploadFile, HTTPException
from app.core.config import settings


def get_upload_dir() -> Path:
    """Get and ensure upload directory exists."""
    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)
    return upload_dir


def validate_file(file: UploadFile) -> None:
    """Validate file type and size."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    # Check file extension
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in settings.allowed_file_types_list:
        raise HTTPException(
            status_code=400,
            detail=f"File type '.{ext}' not allowed. Allowed: {', '.join(settings.allowed_file_types_list)}"
        )

    # Check content type
    allowed_mimes = {
        "pdf": "application/pdf",
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg",
        "png": "image/png",
    }
    expected_mime = allowed_mimes.get(ext)
    if expected_mime and file.content_type and file.content_type != expected_mime:
        # Allow generic octet-stream as some clients don't set proper MIME
        if file.content_type != "application/octet-stream":
            raise HTTPException(
                status_code=400,
                detail=f"Invalid content type '{file.content_type}' for .{ext} file"
            )


async def save_upload(file: UploadFile) -> dict:
    """
    Save an uploaded file to the uploads directory.
    Returns file metadata dict.
    """
    validate_file(file)

    # Generate unique filename
    ext = file.filename.rsplit(".", 1)[-1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    upload_dir = get_upload_dir()
    file_path = upload_dir / unique_name

    # Read and validate size
    content = await file.read()
    if len(content) > settings.max_file_size_bytes:
        raise HTTPException(
            status_code=400,
            detail=f"File size exceeds maximum allowed ({settings.MAX_FILE_SIZE_MB} MB)"
        )

    # Write file
    with open(file_path, "wb") as f:
        f.write(content)

    return {
        "file_name": unique_name,
        "original_name": file.filename,
        "file_path": str(file_path),
        "file_type": ext,
        "file_size": len(content),
    }


def delete_file(file_path: str) -> bool:
    """Delete a file from disk."""
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            return True
    except OSError:
        pass
    return False
