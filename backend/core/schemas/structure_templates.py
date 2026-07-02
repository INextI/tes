from pydantic import BaseModel


class StructureTemplateCreate(BaseModel):
    name: str
    description: str | None = None
    structure: dict
    is_default: bool = False


class StructureTemplateUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    structure: dict | None = None
    is_default: bool | None = None


class StructureTemplateRead(BaseModel):
    id: int
    name: str
    description: str | None
    structure: dict
    is_default: bool

    class Config:
        from_attributes = True