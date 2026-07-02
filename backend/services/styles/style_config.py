from pydantic import BaseModel, Field
from typing import Literal


Alignment = Literal["left", "center", "right", "justify"]


class PageStyle(BaseModel):
    page_width_cm: float = 21.0      # A4
    page_height_cm: float = 29.7

    top_margin_cm: float = 2
    bottom_margin_cm: float = 1
    left_margin_cm: float = 2
    right_margin_cm: float = 1
    mirror_margins: bool = False

class PageNumberStyle(BaseModel):
    font_name: str = "Times New Roman"
    font_size: int = 14
    bold: bool = False
    italic: bool = False
    color: str = "000000"
    alignment: Literal["left", "center", "right"] = "center"

class TextStyle(BaseModel):
    font_name: str = "Times New Roman"
    font_size: int = 14

    bold: bool = False
    italic: bool = False
    underline: bool = False

    alignment: Alignment = "justify"

    first_line_indent_cm: float = 1.25
    left_indent_cm: float = 0
    right_indent_cm: float = 0

    line_spacing: float = 1.5

    space_before_pt: float = 0
    space_after_pt: float = 0
    font_color: str = "000000"
    uppercase: bool = False

    space_before_if_after_heading_pt: float | None = None
    page_break_before: bool = False
    keep_with_next: bool = False
    keep_lines_together: bool = False


class HeadingStyle(TextStyle):
    page_break_before: bool = False
    numbered: bool = False
    toc_level: int = 1
    first_line_indent_cm: float = 0


class HeadingCollection(BaseModel):
    structural: HeadingStyle = Field(
        default_factory=lambda: HeadingStyle(
            alignment="center",
            uppercase=True,
            bold=False,
            numbered=False,
            toc_level=1,
            page_break_before=True,
            keep_with_next=True,
            space_after_pt=12,
        )
    )

    chapter: HeadingStyle = Field(
        default_factory=lambda: HeadingStyle(
            alignment="left",
            uppercase=False,
            bold=False,
            numbered=True,
            toc_level=1,
            first_line_indent_cm=1.25,
            page_break_before=True,
            keep_with_next=True,
            space_after_pt=12,
        )
    )

    section: HeadingStyle = Field(
        default_factory=lambda: HeadingStyle(
            alignment="left",
            uppercase=False,
            bold=False,
            numbered=True,
            toc_level=2,
            first_line_indent_cm=1.25,
            page_break_before=False,
            keep_with_next=True,
            space_before_pt=12,
            space_after_pt=12,
            space_before_if_after_heading_pt=0,
        )
    )

    subsection: HeadingStyle = Field(
        default_factory=lambda: HeadingStyle(
            alignment="left",
            uppercase=False,
            bold=False,
            numbered=True,
            toc_level=2,
            first_line_indent_cm=1.25,
            page_break_before=False,
            keep_with_next=True,
            space_before_pt=12,
            space_after_pt=12,
            space_before_if_after_heading_pt=0,
        )
    )

    appendix: HeadingStyle = Field(
        default_factory=lambda: HeadingStyle(
            alignment="center",
            uppercase=True,
            bold=False,
            page_break_before=True,
            numbered=False,
            toc_level=1,
            first_line_indent_cm=0,
            space_after_pt=12,
        )
    )


class CaptionStyle(TextStyle):
    alignment: Alignment = "center"
    first_line_indent_cm: float = 0


class BibliographyStyle(TextStyle):
    first_line_indent_cm: float = 0
    hanging_indent_cm: float = 0


class FormulaStyle(TextStyle):
    font_name: str = "Cambria Math"
    font_size: int = 14

    alignment: Alignment = "center"
    first_line_indent_cm: float = 0
    italic: bool = False

    number_alignment: Alignment = "right"

    auto_number: bool = True
    renumber_existing: bool = True

    use_invisible_table: bool = True

    number_column_width_cm: float = 1.5

class ListStyle(TextStyle):
    left_indent_cm: float = 1.25
    hanging_indent_cm: float = 0.5
    spacing_before_pt: float = 0
    spacing_after_pt: float = 0
    bullet_character: str = "\uf02d"
    bullet_font_name: str = "Symbol"


class TableStyle(BaseModel):
    style_name: str = "Table Grid"

    font_name: str = "Times New Roman"
    font_size: int = 14

    alignment: Alignment = "left"

    line_spacing: float = 1.0
    space_before_pt: float = 0
    space_after_pt: float = 0

    spacing_before_pt: float = 12
    spacing_after_pt: float = 12
    
    font_color: str = "000000"
    cell_vertical_alignment: Literal["top", "center", "bottom"] = "center"


class ImageStyle(BaseModel):
    width_inches: float = 5.5
    alignment: Alignment = "center"

    spacing_before_pt: float = 12
    spacing_after_pt: float = 12


class NumberingStyle(BaseModel):
    bullet_num_id: int = 5
    number_num_id: int = 1
    level: int = 0
    restart_each_section: bool = False


class TOCStyle(BaseModel):
    title: TextStyle = Field(
        default_factory=lambda: TextStyle(
            font_name="Times New Roman",
            font_size=14,
            bold=False,
            alignment="center",
            first_line_indent_cm=0,
            uppercase=True,
            space_after_pt=12,
        )
    )

    max_level: int = 3
    hyperlink: bool = True


class VKRStyleConfig(BaseModel):
    page: PageStyle = Field(default_factory=PageStyle)

    normal: TextStyle = Field(default_factory=TextStyle)

    headings: HeadingCollection = Field(default_factory=HeadingCollection)

    list_item: ListStyle = Field(default_factory=ListStyle)

    bibliography: BibliographyStyle = Field(default_factory=BibliographyStyle)

    figure_caption: CaptionStyle = Field(default_factory=CaptionStyle)
    table_caption: CaptionStyle = Field(default_factory=CaptionStyle)

    formula: FormulaStyle = Field(default_factory=FormulaStyle)

    table: TableStyle = Field(default_factory=TableStyle)
    image: ImageStyle = Field(default_factory=ImageStyle)

    page_number: PageNumberStyle = Field(default_factory=PageNumberStyle)

    toc: TOCStyle = Field(default_factory=TOCStyle)

    numbering: NumberingStyle = Field(default_factory=NumberingStyle)