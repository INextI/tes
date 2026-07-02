from pydantic import BaseModel

from services.styles.style_config import VKRStyleConfig


class StyleTemplateCreate(BaseModel):
    name: str
    description: str | None = None
    config: VKRStyleConfig
    is_default: bool = False


class StyleTemplateRead(BaseModel):
    id: int
    name: str
    description: str | None
    config: dict
    is_default: bool

    model_config = {
        "from_attributes": True
    }