from sqlalchemy.ext.asyncio import AsyncSession

from crud import style_template as style_templates_crud
from services.styles.style_config import VKRStyleConfig


async def resolve_style_config(
    session: AsyncSession,
    style_template_id: int | None = None,
    fallback_config: dict | None = None,
) -> VKRStyleConfig:
    if style_template_id is not None:
        template = await style_templates_crud.get_style_template(
            session,
            style_template_id,
        )

        if template:
            return VKRStyleConfig(**template.config)

    default_template = await style_templates_crud.get_default_style_template(session)

    if default_template:
        return VKRStyleConfig(**default_template.config)

    if fallback_config:
        return VKRStyleConfig(**fallback_config)

    return VKRStyleConfig()