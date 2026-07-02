import os
import uuid
import shutil
from fastapi import UploadFile


UPLOAD_DIR = "uploads/documents/original"
GENERATED_DIR = "uploads/documents/generated"


os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(GENERATED_DIR, exist_ok=True)


def save_upload_file(file: UploadFile) -> tuple[str, str, int | None]:
    stored_filename = f"{uuid.uuid4().hex}_{file.filename}"
    file_path = os.path.join(UPLOAD_DIR, stored_filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    size_bytes = os.path.getsize(file_path)

    return stored_filename, file_path, size_bytes


def make_generated_docx_path(prefix: str = "vkr") -> tuple[str, str]:
    filename = f"{prefix}_{uuid.uuid4().hex}.docx"
    path = os.path.join(GENERATED_DIR, filename)

    return filename, path