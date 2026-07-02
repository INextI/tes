from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.models.structure_template import StructureTemplate
from core.schemas.structure_templates import (
    StructureTemplateCreate,
    StructureTemplateUpdate,
)


async def get_all(session: AsyncSession):
    result = await session.execute(
        select(StructureTemplate).order_by(StructureTemplate.id)
    )
    return result.scalars().all()


async def get_by_id(session: AsyncSession, template_id: int):
    return await session.get(StructureTemplate, template_id)


async def create(session: AsyncSession, data: StructureTemplateCreate):
    template = StructureTemplate(**data.model_dump())

    session.add(template)
    await session.commit()
    await session.refresh(template)

    return template


async def update(
    session: AsyncSession,
    template: StructureTemplate,
    data: StructureTemplateUpdate,
):
    values = data.model_dump(exclude_unset=True)

    for key, value in values.items():
        setattr(template, key, value)

    await session.commit()
    await session.refresh(template)

    return template


async def delete(session: AsyncSession, template: StructureTemplate):
    await session.delete(template)
    await session.commit()

async def get_by_name(session: AsyncSession, name: str):
    result = await session.execute(
        select(StructureTemplate).where(StructureTemplate.name == name)
    )
    return result.scalar_one_or_none()