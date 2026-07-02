from typing import Annotated
from fastapi import APIRouter, HTTPException, Depends
from core.models.db_helper import db_helper
from core.schemas.structure_templates import (
    StructureTemplateCreate,
    StructureTemplateUpdate,
    StructureTemplateRead,
)
from crud import structure_templates as crud
from sqlalchemy.ext.asyncio import AsyncSession
from services.document_processing.default_structure_templates import get_default_vkr_structure_template

router = APIRouter(
    prefix="/structure-templates",
    tags=["Structure templates"],
)

SessionDep = Annotated[AsyncSession, Depends(db_helper.session_getter)]

@router.get("", response_model=list[StructureTemplateRead])
async def get_templates(session: SessionDep):
    return await crud.get_all(session)


@router.get("/{template_id}", response_model=StructureTemplateRead)
async def get_template(template_id: int, session: SessionDep):
    template = await crud.get_by_id(session, template_id)

    if not template:
        raise HTTPException(status_code=404, detail="Structure template not found")

    return template


@router.post("", response_model=StructureTemplateRead)
async def create_template(
    payload: StructureTemplateCreate,
    session: SessionDep,
):
    return await crud.create(session, payload)


@router.put("/{template_id}", response_model=StructureTemplateRead)
async def update_template(
    template_id: int,
    payload: StructureTemplateUpdate,
    session: SessionDep,
):
    template = await crud.get_by_id(session, template_id)

    if not template:
        raise HTTPException(status_code=404, detail="Structure template not found")

    return await crud.update(session, template, payload)


@router.delete("/{template_id}")
async def delete_template(template_id: int, session: SessionDep):
    template = await crud.get_by_id(session, template_id)

    if not template:
        raise HTTPException(status_code=404, detail="Structure template not found")

    await crud.delete(session, template)

    return {"status": "deleted"}

@router.post("/create-default", response_model=StructureTemplateRead)
async def create_default_template(session: SessionDep):
    existing = await crud.get_by_name(session, "Шаблон ВКР")

    if existing:
        return existing

    payload = StructureTemplateCreate(
        name="Шаблон ВКР",
        description="Базовая структура выпускной квалификационной работы",
        structure=get_default_vkr_structure_template(),
        is_default=True,
    )

    return await crud.create(session, payload)