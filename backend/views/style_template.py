from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from core.models.db_helper import db_helper
from crud import style_template as style_templates_crud
from core.schemas.style_template import StyleTemplateCreate, StyleTemplateRead

router = APIRouter(prefix="/style-templates", tags=["Style templates"])

SessionDep = Annotated[AsyncSession, Depends(db_helper.session_getter)]


@router.get("", response_model=list[StyleTemplateRead])
async def list_style_templates(session: SessionDep):
    return await style_templates_crud.get_all_style_templates(session)


@router.get("/default", response_model=StyleTemplateRead)
async def get_default_style_template(session: SessionDep):
    template = await style_templates_crud.get_default_style_template(session)

    if not template:
        raise HTTPException(status_code=404, detail="Default template not found")

    return template


@router.post("", response_model=StyleTemplateRead)
async def create_style_template(
    data: StyleTemplateCreate,
    session: SessionDep,
):
    return await style_templates_crud.create_style_template(
        session,
        name=data.name,
        description=data.description,
        config=data.config.model_dump(),
        is_default=data.is_default,
    )


@router.get("/{template_id}", response_model=StyleTemplateRead)
async def get_style_template(
    template_id: int,
    session: SessionDep,
):
    template = await style_templates_crud.get_style_template(session, template_id)

    if not template:
        raise HTTPException(status_code=404, detail="Template not found")

    return template

@router.delete("/{template_id}")
async def delete_style_template(
    template_id: int,
    session: SessionDep,
):
    template = await style_templates_crud.get_style_template(
        session,
        template_id,
    )

    if not template:
        raise HTTPException(
            status_code=404,
            detail="Template not found",
        )

    await style_templates_crud.delete_style_template(
        session,
        template,
    )

    return {
        "status": "deleted",
        "template_id": template_id,
    }

@router.post("/create-default", response_model=StyleTemplateRead)
async def create_default_style_template(
    session: SessionDep,
):
    return await style_templates_crud.create_default_style_template(session)