import os
import uuid
import uvicorn
import shutil
import json
from fastapi import FastAPI, UploadFile, File, Query, Form, Body
from fastapi.responses import FileResponse

from services.document_processing.structure_detector import StructureDetector
from services.document_processing.docx_formatter import DocxFormatter
from services.document_processing.docx_reader import DocxReader

from models import FormattingOptions, ParsedDocument, DocumentBlock
from services.styles.style_config import VKRStyleConfig
from fastapi.middleware.cors import CORSMiddleware

import traceback
from fastapi.responses import JSONResponse
from services.document_processing.document_sessions import DOCUMENT_SESSIONS

from core.models.db_helper import db_helper
from views import documents, style_template
from views.structure_templates import router as structure_templates_router


app = FastAPI(title="VKR Formatter")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["Content-Disposition"],
)



OUTPUT_DIR = "generated"
UPLOAD_DIR = "uploads"

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(UPLOAD_DIR, exist_ok=True)


app.include_router(documents.router)
app.include_router(style_template.router)
app.include_router(structure_templates_router)


@app.on_event("shutdown")
async def shutdown():
    await db_helper.dispose()

@app.get("/debug/ping")
async def debug_ping():
    print("PING ROUTE CALLED")
    return {"status": "ok"}



if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)