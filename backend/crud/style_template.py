from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.models.style_template import StyleTemplate
from services.styles.style_config import VKRStyleConfig

async def get_all_style_templates(session: AsyncSession) -> list[StyleTemplate]:
    result = await session.execute(
        select(StyleTemplate).order_by(StyleTemplate.id)
    )
    return list(result.scalars().all())


async def get_style_template(
    session: AsyncSession,
    template_id: int,
) -> StyleTemplate | None:
    return await session.get(StyleTemplate, template_id)


async def get_default_style_template(session: AsyncSession) -> StyleTemplate | None:
    result = await session.execute(
        select(StyleTemplate).where(StyleTemplate.is_default.is_(True))
    )
    return result.scalars().first()


async def create_style_template(
    session: AsyncSession,
    *,
    name: str,
    description: str | None,
    config: dict,
    is_default: bool = False,
) -> StyleTemplate:
    if is_default:
        await reset_default_templates(session)

    template = StyleTemplate(
        name=name,
        description=description,
        config=config,
        is_default=is_default,
    )

    session.add(template)
    await session.commit()
    await session.refresh(template)

    return template


async def delete_style_template(
    session: AsyncSession,
    template: StyleTemplate,
) -> None:
    await session.delete(template)
    await session.commit()

async def reset_default_templates(session: AsyncSession) -> None:
    templates = await get_all_style_templates(session)

    for template in templates:
        template.is_default = False

    await session.commit()

async def create_default_style_template(session: AsyncSession) -> StyleTemplate:
    existing_default = await get_default_style_template(session)

    if existing_default:
        return existing_default

    config = VKRStyleConfig()

    template = StyleTemplate(
        name="ВКР ГОСТ",
        description="Дефолтный шаблон оформления ВКР",
        config=config.model_dump(mode="json"),
        is_default=True,
    )

    session.add(template)
    await session.commit()
    await session.refresh(template)

    return template