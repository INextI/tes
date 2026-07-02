from typing import Annotated

from fastapi import APIRouter, UploadFile, File, Query, Form, Body, Depends
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from core.models.db_helper import db_helper
from crud import documents as documents_crud
from crud import structure_templates as structure_templates_crud

from services.document_processing.structure_detector import StructureDetector
from services.document_processing.docx_formatter import DocxFormatter
from services.document_processing.docx_reader import DocxReader
from services.document_processing.file_storage import (
    save_upload_file,
    make_generated_docx_path,
)
from services.document_processing.structure_serializer import (
    parsed_to_json_structure,
    make_json_safe,
)

from services.document_processing.document_sessions import DOCUMENT_SESSIONS
from services.styles.style_config import VKRStyleConfig
from models import FormattingOptions, ParsedDocument, DocumentBlock
from services.styles.style_template_resolver import resolve_style_config

import traceback
import json
import uuid
import os

router = APIRouter(prefix="/documents", tags=["Documents"])

SessionDep = Annotated[AsyncSession, Depends(db_helper.session_getter)]

detector = StructureDetector()
formatter = DocxFormatter(
    style_config=VKRStyleConfig()
)
reader = DocxReader()

OUTPUT_DIR = "generated"
UPLOAD_DIR = "uploads"

@router.post("/parse/docx")
async def parse_docx(
    session: SessionDep,
    file: UploadFile = File(...),
):
    try:
        stored_filename, input_path, size_bytes = save_upload_file(file)

        raw_blocks = reader.read_blocks(input_path)
        parsed = detector.parse_blocks(raw_blocks)
        parsed.source_docx_path = input_path

        document_id = uuid.uuid4().hex

        response_structure = parsed_to_json_structure(parsed)
        response_structure["document_id"] = document_id

        db_document = await documents_crud.create_document(
            session,
            original_filename=file.filename or "document.docx",
            stored_filename=stored_filename,
            file_path=input_path,
            mime_type=file.content_type,
            size_bytes=size_bytes,
            parsed_structure=response_structure,
            status="parsed",
        )

        response_structure["db_document_id"] = db_document.id

        DOCUMENT_SESSIONS[document_id] = {
            "parsed": parsed,
            "source_path": input_path,
            "db_document_id": db_document.id,
        }

        return response_structure

    except Exception as e:
        print("PARSE DOCX ERROR:")
        traceback.print_exc()

        return JSONResponse(
            status_code=500,
            content={
                "error": "parse_docx_failed",
                "details": str(e),
            },
        )

@router.post("/format/docx")
async def format_docx(
    session: SessionDep,
    file: UploadFile = File(...),
    add_page_numbers: bool = Query(True),
    page_numbers_start_page: int = Query(2, ge=1),
    page_number_start_value: int = Query(1, ge=1),
    add_table_of_contents: bool = Query(True),
    style_template_id: int | None = Query(None),
):
    try:
        stored_filename, input_path, size_bytes = save_upload_file(file)

        raw_blocks = reader.read_blocks(input_path)
        parsed = detector.parse_blocks(raw_blocks)
        parsed.source_docx_path = input_path

        structure = parsed_to_json_structure(parsed)

        db_document = await documents_crud.create_document(
            session,
            original_filename=file.filename or "document.docx",
            stored_filename=stored_filename,
            file_path=input_path,
            mime_type=file.content_type,
            size_bytes=size_bytes,
            parsed_structure=structure,
            status="formatted",
        )

        output_filename, output_path = make_generated_docx_path("vkr")

        options = FormattingOptions(
            add_page_numbers=add_page_numbers,
            page_numbers_start_page=page_numbers_start_page,
            page_number_start_value=page_number_start_value,
            add_table_of_contents=add_table_of_contents,
        )

        style_config = await resolve_style_config(
            session,
            style_template_id=style_template_id,
        )

        custom_formatter = DocxFormatter(style_config=style_config)
        custom_formatter.create_docx(parsed, output_path, options)

        await documents_crud.create_document_version(
            session,
            document_id=db_document.id,
            version_number=1,
            file_path=output_path,
            structure=structure,
            style_template_id=style_template_id,
        )

        return FileResponse(
            output_path,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            filename="formatted_vkr.docx",
        )

    except Exception as e:
        print("FORMAT DOCX ERROR:")
        traceback.print_exc()

        return JSONResponse(
            status_code=500,
            content={
                "error": "format_docx_failed",
                "details": str(e),
            },
        )

    except Exception as e:
        print("FORMAT DOCX ERROR:")
        traceback.print_exc()

        return JSONResponse(
            status_code=500,
            content={
                "error": "format_docx_failed",
                "details": str(e),
            },
        )


@router.post("/format/docx/custom-style")
async def format_docx_custom_style(
    session: SessionDep,
    file: UploadFile = File(...),
    style_config_json: str | None = Form(None),
    add_page_numbers: bool = Query(True),
    page_numbers_start_page: int = Query(2, ge=1),
    page_number_start_value: int = Query(1, ge=1),
    add_table_of_contents: bool = Query(True),
    style_template_id: int | None = Query(None),
):
    try:
        stored_filename, input_path, size_bytes = save_upload_file(file)

        style_dict = None

        if style_config_json:
            try:
                style_dict = json.loads(style_config_json)
            except Exception as e:
                return JSONResponse(
                    status_code=400,
                    content={
                        "error": "invalid_style_config_json",
                        "details": str(e),
                    },
                )

        style_config = await resolve_style_config(
            session,
            style_template_id=style_template_id,
            fallback_config=style_dict,
        )

        raw_blocks = reader.read_blocks(input_path)
        parsed = detector.parse_blocks(raw_blocks)
        parsed.source_docx_path = input_path

        structure = parsed_to_json_structure(parsed)

        db_document = await documents_crud.create_document(
            session,
            original_filename=file.filename or "document.docx",
            stored_filename=stored_filename,
            file_path=input_path,
            mime_type=file.content_type,
            size_bytes=size_bytes,
            parsed_structure=structure,
            status="formatted",
        )

        output_filename, output_path = make_generated_docx_path("vkr_custom")

        options = FormattingOptions(
            add_page_numbers=add_page_numbers,
            page_numbers_start_page=page_numbers_start_page,
            page_number_start_value=page_number_start_value,
            add_table_of_contents=add_table_of_contents,
        )

        custom_formatter = DocxFormatter(style_config=style_config)
        custom_formatter.create_docx(parsed, output_path, options)

        await documents_crud.create_document_version(
            session,
            document_id=db_document.id,
            version_number=1,
            file_path=output_path,
            structure=structure,
            style_template_id=style_template_id,
        )

        return FileResponse(
            output_path,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            filename="formatted_vkr_custom.docx",
        )

    except Exception as e:
        print("FORMAT DOCX CUSTOM STYLE ERROR:")
        traceback.print_exc()

        return JSONResponse(
            status_code=500,
            content={
                "error": "format_docx_custom_style_failed",
                "details": str(e),
            },
        )

@router.post("/format/blocks/custom-style")
async def format_blocks_custom_style(
    session: SessionDep,
    payload: dict = Body(...),
    add_page_numbers: bool = Query(True),
    page_numbers_start_page: int = Query(2, ge=1),
    page_number_start_value: int = Query(1, ge=1),
    add_table_of_contents: bool = Query(True),
    style_template_id: int | None = Query(None),
):
    try:
        blocks_data = payload.get("blocks", [])
        style_config_data = payload.get("style_config", {})

        blocks = [DocumentBlock(**block) for block in blocks_data]

        parsed = ParsedDocument(
            title=payload.get("title"),
            author=payload.get("author"),
            blocks=blocks,
        )

        structure = {
            "title": parsed.title,
            "author": parsed.author,
            "blocks": make_json_safe(blocks_data),
        }

        style_config = await resolve_style_config(
            session,
            style_template_id=style_template_id,
            fallback_config=style_config_data,
        )

        db_document = await documents_crud.create_document(
            session,
            original_filename="blocks_input.json",
            stored_filename="blocks_input.json",
            file_path="",
            mime_type="application/json",
            size_bytes=None,
            parsed_structure=structure,
            status="formatted_from_blocks",
        )

        output_filename, output_path = make_generated_docx_path("vkr_blocks")

        options = FormattingOptions(
            add_page_numbers=add_page_numbers,
            page_numbers_start_page=page_numbers_start_page,
            page_number_start_value=page_number_start_value,
            add_table_of_contents=add_table_of_contents,
        )

        custom_formatter = DocxFormatter(style_config=style_config)
        custom_formatter.create_docx(parsed, output_path, options)

        await documents_crud.create_document_version(
            session,
            document_id=db_document.id,
            version_number=1,
            file_path=output_path,
            structure=structure,
            style_template_id=style_template_id,
        )

        return FileResponse(
            output_path,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            filename="formatted_vkr_from_blocks.docx",
        )

    except Exception as e:
        print("FORMAT BLOCKS ERROR:")
        traceback.print_exc()

        return JSONResponse(
            status_code=500,
            content={
                "error": "format_blocks_failed",
                "details": str(e),
            },
        )
    
@router.post("/rebuild")
async def rebuild_document(
    session: SessionDep,
    payload: dict = Body(...),
    add_page_numbers: bool = Query(True),
    page_numbers_start_page: int = Query(2, ge=1),
    page_number_start_value: int = Query(1, ge=1),
    add_table_of_contents: bool = Query(True),
    style_template_id: int | None = Query(None),
):
    try:
        document_id = payload.get("document_id")
        blocks_order = payload.get("blocks", [])
        style_config_data = payload.get("style_config", {})

        if not document_id or document_id not in DOCUMENT_SESSIONS:
            return JSONResponse(
                status_code=404,
                content={
                    "error": "document_session_not_found",
                    "details": "Документ не найден. Повторно распознайте структуру.",
                },
            )

        session_data = DOCUMENT_SESSIONS[document_id]
        original_parsed = session_data["parsed"]
        db_document_id = session_data.get("db_document_id")

        original_blocks_by_id = {
            index: block
            for index, block in enumerate(original_parsed.blocks)
        }

        reordered_blocks = []

        for block_data in blocks_order:
            block_id = block_data.get("id")

            if block_id in original_blocks_by_id:
                original_block = original_blocks_by_id[block_id]

                original_block.text = block_data.get("text", original_block.text)
                original_block.type = block_data.get("type", original_block.type)
                original_block.level = block_data.get("level", original_block.level)
                original_block.role = block_data.get("role", original_block.role)
                original_block.metadata.update(block_data.get("metadata", {}))

                if original_block.metadata.get("manually_changed_type"):
                    original_block.source_xml_element = None
                    original_block.inlines = []
                    original_block.formula_xml = None

                reordered_blocks.append(original_block)

            else:
                reordered_blocks.append(
                    DocumentBlock(
                        type=block_data.get("type", "paragraph"),
                        text=block_data.get("text", ""),
                        level=block_data.get("level"),
                        role=block_data.get("role"),
                        metadata=block_data.get("metadata", {}),
                        rows=block_data.get("rows"),
                    )
                )

        rebuilt_parsed = ParsedDocument(
            title=original_parsed.title,
            author=original_parsed.author,
            blocks=reordered_blocks,
            source_docx_path=session_data.get("source_path"),
        )

        style_config = await resolve_style_config(
            session,
            style_template_id=style_template_id,
            fallback_config=style_config_data,
        )

        options = FormattingOptions(
            add_page_numbers=add_page_numbers,
            page_numbers_start_page=page_numbers_start_page,
            page_number_start_value=page_number_start_value,
            add_table_of_contents=add_table_of_contents,
        )

        output_filename, output_path = make_generated_docx_path("vkr_rebuild")

        custom_formatter = DocxFormatter(style_config=style_config)
        custom_formatter.create_docx(rebuilt_parsed, output_path, options)

        if db_document_id:
            version_number = await documents_crud.get_next_version_number(
                session,
                db_document_id,
            )

            await documents_crud.create_document_version(
                session,
                document_id=db_document_id,
                version_number=version_number,
                file_path=output_path,
                structure={
                    "title": rebuilt_parsed.title,
                    "author": rebuilt_parsed.author,
                    "blocks": make_json_safe(blocks_order),
                },
                style_template_id=style_template_id,
            )

        return FileResponse(
            output_path,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            filename="rebuilt_vkr.docx",
        )

    except Exception as e:
        print("REBUILD DOCUMENT ERROR:")
        traceback.print_exc()

        return JSONResponse(
            status_code=500,
            content={
                "error": "rebuild_document_failed",
                "details": str(e),
            },
        )
    

def flatten_structure_nodes(nodes: list[dict]) -> list[DocumentBlock]:
    blocks: list[DocumentBlock] = []

    def walk(items: list[dict]):
        for node in items:
            node_type = node.get("type", "paragraph")

            if node_type == "heading":
                blocks.append(
                    DocumentBlock(
                        type="heading",
                        text=node.get("text") or node.get("title") or "",
                        level=node.get("level"),
                        role=node.get("role"),
                        metadata={
                            "source": "structure_template",
                            "template_node_id": node.get("id"),
                        },
                    )
                )

            elif node_type == "paragraph":
                blocks.append(
                    DocumentBlock(
                        type="paragraph",
                        text=node.get("text", ""),
                        metadata={
                            "source": "structure_template",
                            "template_node_id": node.get("id"),
                        },
                    )
                )

            elif node_type == "list_item":
                blocks.append(
                    DocumentBlock(
                        type="list_item",
                        text=node.get("text", ""),
                        metadata={
                            "source": "structure_template",
                            "template_node_id": node.get("id"),
                            "list_type": node.get("list_type", "bullet"),
                        },
                    )
                )

            children = node.get("children") or []
            if children:
                walk(children)

    walk(nodes)
    return blocks

@router.post("/create-from-template")
async def create_document_from_template(
    session: SessionDep,
    payload: dict = Body(...),
):
    try:
        template_id = payload.get("template_id")

        if not template_id:
            return JSONResponse(
                status_code=400,
                content={
                    "error": "template_id_required",
                    "details": "Не передан template_id",
                },
            )

        template = await structure_templates_crud.get_by_id(session, int(template_id))

        if not template:
            return JSONResponse(
                status_code=404,
                content={
                    "error": "structure_template_not_found",
                    "details": "Шаблон структуры не найден",
                },
            )

        structure = template.structure
        nodes = structure.get("nodes", [])

        parsed = ParsedDocument(
            title=structure.get("title"),
            author=None,
            blocks=flatten_structure_nodes(nodes),
        )

        document_id = uuid.uuid4().hex

        DOCUMENT_SESSIONS[document_id] = {
            "parsed": parsed,
            "source_path": None,
            "mode": "created_from_template",
            "structure_template_id": template.id,
        }

        return {
            "document_id": document_id,
            "title": parsed.title,
            "author": parsed.author,
            "blocks": [
                {
                    "id": index,
                    "type": block.type,
                    "text": block.text,
                    "level": block.level,
                    "role": block.role,
                    "metadata": block.metadata,
                    "rows": block.rows,
                }
                for index, block in enumerate(parsed.blocks)
            ],
        }

    except Exception as e:
        traceback.print_exc()

        return JSONResponse(
            status_code=500,
            content={
                "error": "create_document_from_template_failed",
                "details": str(e),
            },
        )