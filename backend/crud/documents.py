from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from core.models.document import Document, DocumentVersion


async def create_document(
    session: AsyncSession,
    *,
    original_filename: str,
    stored_filename: str,
    file_path: str,
    mime_type: str | None,
    size_bytes: int | None,
    parsed_structure: dict | None = None,
    status: str = "uploaded",
) -> Document:
    document = Document(
        original_filename=original_filename,
        stored_filename=stored_filename,
        file_path=file_path,
        mime_type=mime_type,
        size_bytes=size_bytes,
        parsed_structure=parsed_structure,
        status=status,
    )

    session.add(document)
    await session.commit()
    await session.refresh(document)

    return document


async def get_document(
    session: AsyncSession,
    document_id: int,
) -> Document | None:
    return await session.get(Document, document_id)


async def update_document_structure(
    session: AsyncSession,
    document: Document,
    parsed_structure: dict,
    status: str = "parsed",
) -> Document:
    document.parsed_structure = parsed_structure
    document.status = status

    await session.commit()
    await session.refresh(document)

    return document


async def create_document_version(
    session: AsyncSession,
    *,
    document_id: int,
    version_number: int,
    file_path: str,
    structure: dict | None,
    style_template_id: int | None = None,
) -> DocumentVersion:
    version = DocumentVersion(
        document_id=document_id,
        version_number=version_number,
        file_path=file_path,
        structure=structure,
        style_template_id=style_template_id,
    )

    session.add(version)
    await session.commit()
    await session.refresh(version)

    return version

async def get_next_version_number(
    session: AsyncSession,
    document_id: int,
) -> int:
    result = await session.execute(
        select(func.max(DocumentVersion.version_number))
        .where(DocumentVersion.document_id == document_id)
    )

    max_version = result.scalar_one_or_none()

    return (max_version or 0) + 1