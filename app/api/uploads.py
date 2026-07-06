"""File upload serving API."""
import os
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from app.services.auth_service import get_current_user
from app.core.config import settings
from app.models.user import User

router = APIRouter(prefix="/api/uploads", tags=["Uploads"])


@router.get("/{filename}")
def serve_file(filename: str, current_user: User = Depends(get_current_user)):
    """Serve uploaded files (auth required)."""
    file_path = os.path.join(settings.UPLOAD_DIR, filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")

    # Determine content type
    ext = filename.rsplit(".", 1)[-1].lower()
    content_types = {"pdf": "application/pdf", "jpg": "image/jpeg",
                     "jpeg": "image/jpeg", "png": "image/png"}
    content_type = content_types.get(ext, "application/octet-stream")

    return FileResponse(file_path, media_type=content_type, filename=filename)
