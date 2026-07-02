from pydantic import BaseModel, Field
from typing import List, Optional, Any

class InlineElement(BaseModel):
    type: str
    text: Optional[str] = None
    formula_xml: Optional[str] = None
    formula_element: Any = Field(default=None, exclude=True)

    model_config = {
        "arbitrary_types_allowed": True
    }

class DocumentBlock(BaseModel):
    type: str
    text: Optional[str] = None
    level: Optional[int] = None
    role: str | None = None
    metadata: dict = Field(default_factory=dict)
    rows: Optional[list] = None
    formula_xml: Optional[str] = None
    formula_number: int | None = None
    inlines: List[InlineElement] = Field(default_factory=list)
    source_xml_element: Any = None

    model_config = {
        "arbitrary_types_allowed": True
    }


class ParsedDocument(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    blocks: List[DocumentBlock]
    source_docx_path: Optional[str] = None

class FormattingOptions(BaseModel):
    add_page_numbers: bool = True
    add_table_of_contents: bool = True
    page_numbers_start_page: int = 2
    page_number_start_value: int = 1