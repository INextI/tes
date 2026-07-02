import os
import re
import uuid
from docx.oxml.ns import qn
from typing import Iterator
from docx import Document
from docx.document import Document as DocxDocument
from docx.table import Table
from docx.text.paragraph import Paragraph
from docx.oxml.text.paragraph import CT_P
from docx.oxml.table import CT_Tbl
from lxml import etree
from copy import deepcopy
from models import DocumentBlock, InlineElement


class DocxReader:
    def __init__(self, media_dir: str = "uploads/media"):
        self.media_dir = media_dir
        os.makedirs(self.media_dir, exist_ok=True)

    def read_blocks(self, file_path: str) -> list[DocumentBlock]:
        doc = Document(file_path)
        blocks: list[DocumentBlock] = []

        for element in self.iter_block_items(doc):
            if isinstance(element, Paragraph):
                image_blocks = self.extract_images_from_paragraph(element, doc)
                inlines = self.extract_paragraph_inlines(element)
                has_page_break = self.paragraph_has_page_break(element)

                ######## DEBUG ######### 

                # plain_debug = []

                # for inline in inlines:
                #     if inline.type == "text":
                #         plain_debug.append(inline.text or "")
                #     elif inline.type == "formula":
                #         plain_debug.append("[FORMULA]")

                # print("INLINE DEBUG:", "".join(plain_debug))

                ######## DEBUG ######### 

                plain_text = "".join(
                    inline.text or ""
                    for inline in inlines
                    if inline.type == "text"
                ).strip()

                is_list = self.is_list_paragraph(element)

                manual_bullet = self.starts_with_manual_bullet(plain_text)

                has_formula = any(inline.type == "formula" for inline in inlines)

                if has_formula and self.is_paragraph_with_trailing_formula(element):
                    text_before_formula = self.extract_text_before_formula(inlines)
                    number = self.extract_formula_number_from_paragraph(element)
                    math_element = self.extract_first_math_element_from_paragraph(element)

                    blocks.append(
                        DocumentBlock(
                            type="paragraph",
                            text=text_before_formula,
                            inlines=[],
                            source_xml_element=None,
                            metadata={
                                "source": "docx_paragraph_before_formula",
                                "style": element.style.name if element.style else None,
                                "has_formula": False,
                            },
                        )
                    )

                    blocks.append(
                        DocumentBlock(
                            type="formula",
                            text="",
                            source_xml_element=math_element,
                            metadata={
                                "source": "equation_paragraph",
                                "formula_number": number,
                            },
                        )
                    )

                    continue

                if has_formula and self.is_standalone_formula_paragraph(element):
                    number = self.extract_formula_number_from_paragraph(element)
                    math_element = self.extract_first_math_element_from_paragraph(element)

                    blocks.append(
                        DocumentBlock(
                            type="formula",
                            text="",
                            source_xml_element=math_element,
                            metadata={
                                "source": "equation_paragraph",
                                "formula_number": number,
                            },
                        )
                    )

                    continue

                if manual_bullet:
                    blocks.append(
                        DocumentBlock(
                            type="paragraph",
                            text=plain_text,
                            inlines=inlines,
                            source_xml_element=deepcopy(element._element),
                            metadata={
                                "source": "docx_manual_bullet",
                                "style": element.style.name if element.style else None,
                                "has_formula": has_formula,
                            },
                        )
                    )
                    blocks.extend(image_blocks)

                    if has_page_break:
                        blocks.append(DocumentBlock(type="page_break", text=""))
                    continue

                if is_list:
                    blocks.append(
                        DocumentBlock(
                            type="list_item",
                            text=plain_text,
                            inlines=inlines,
                            source_xml_element=deepcopy(element._element),
                            metadata={
                                "source": "docx_list_item",
                                "style": element.style.name if element.style else None,
                                "list_level": self.get_list_level(element),
                                "has_formula": has_formula,
                            },
                        )
                    )
                    blocks.extend(image_blocks)

                    if has_page_break:
                        blocks.append(DocumentBlock(type="page_break", text=""))
                    continue



                if plain_text or has_formula:
                    blocks.append(
                        DocumentBlock(
                            type="paragraph",
                            text=plain_text,
                            inlines=inlines,
                            metadata={
                                "source": "docx_paragraph",
                                "style": element.style.name if element.style else None,
                                "has_formula": has_formula,
                            },
                        )
                    )

                blocks.extend(image_blocks)

                if has_page_break:
                    blocks.append(DocumentBlock(type="page_break", text=""))

            elif isinstance(element, Table):
                rows = self.extract_table(element)

                is_equation_table = self.is_equation_table(element)
                formula_number = self.extract_equation_table_number(element) if is_equation_table else None

                blocks.append(
                    DocumentBlock(
                        type="table",
                        rows=rows,
                        source_xml_element=deepcopy(element._element),
                        metadata={
                            "source": "docx_table",
                            "rows_count": len(rows),
                            "columns_count": len(rows[0]) if rows else 0,
                            "has_formula": "oMath" in element._element.xml or "oMathPara" in element._element.xml,
                            "is_equation_table": is_equation_table,
                            "formula_number": formula_number,
                        },
                    )
                )
        #print("PAGE BREAKS:", len([b for b in blocks if b.type == "page_break"]))
        return blocks
    
    def extract_paragraph_inlines(self, paragraph: Paragraph) -> list[InlineElement]:
        inlines: list[InlineElement] = []

        for child in paragraph._element.iterchildren():

            if child.tag.endswith("}hyperlink"):
                texts = child.xpath(".//w:t/text()")
                if texts:
                    inlines.append(
                        InlineElement(
                            type="text",
                            text="".join(texts)
                        )
                    )
                continue

            if child.tag.endswith("}r"):
                for run_child in child.iterchildren():

                    if run_child.tag.endswith("}t"):
                        if run_child.text:
                            inlines.append(
                                InlineElement(
                                    type="text",
                                    text=run_child.text
                                )
                            )

                    elif run_child.tag.endswith("}oMath") or run_child.tag.endswith("}oMathPara"):
                        formula_xml = etree.tostring(run_child, encoding="unicode")
                        inlines.append(
                            InlineElement(
                                type="formula",
                                formula_xml=formula_xml,
                                formula_element=deepcopy(run_child)
                            )
                        )

                    else:
                        formulas = run_child.xpath(".//m:oMath | .//m:oMathPara")
                        for formula in formulas:
                            formula_xml = etree.tostring(formula, encoding="unicode")
                            inlines.append(
                                InlineElement(
                                    type="formula",
                                    formula_xml=formula_xml,
                                    formula_element=deepcopy(formula)
                                )
                            )

            elif child.tag.endswith("}oMath") or child.tag.endswith("}oMathPara"):
                formula_xml = etree.tostring(child, encoding="unicode")
                inlines.append(
                    InlineElement(
                        type="formula",
                        formula_xml=formula_xml,
                        formula_element=deepcopy(child)
                    )
                )

        return inlines

    def read_text(self, file_path: str) -> str:
        blocks = self.read_blocks(file_path)

        lines = []
        for block in blocks:
            if block.text:
                lines.append(block.text)

        return "\n".join(lines)

    def iter_block_items(self, doc: DocxDocument) -> Iterator[Paragraph | Table]:
        body = doc.element.body

        for child in body.iterchildren():
            if isinstance(child, CT_P):
                yield Paragraph(child, doc)
            elif isinstance(child, CT_Tbl):
                yield Table(child, doc)

    def extract_table(self, table: Table) -> list[list[dict]]:
        rows: list[list[dict]] = []

        for row in table.rows:
            cells = []

            for cell in row.cells:
                cell_blocks = []

                for paragraph in cell.paragraphs:
                    inlines = self.extract_paragraph_inlines(paragraph)

                    plain_text = "".join(
                        inline.text or ""
                        for inline in inlines
                        if inline.type == "text"
                    ).strip()

                    if plain_text or inlines:
                        cell_blocks.append({
                            "text": plain_text,
                            "inlines": [inline.model_dump() for inline in inlines]
                        })

                cells.append({
                    "blocks": cell_blocks
                })

            rows.append(cells)

        return rows

    def extract_images_from_paragraph(
        self,
        paragraph: Paragraph,
        doc: DocxDocument
    ) -> list[DocumentBlock]:
        image_blocks: list[DocumentBlock] = []

        drawings = paragraph._element.xpath(".//w:drawing")

        for drawing in drawings:
            blips = drawing.xpath(".//a:blip")

            for blip in blips:
                embed_id = blip.get(
                    "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed"
                )

                if not embed_id:
                    continue

                image_part = doc.part.related_parts.get(embed_id)

                if not image_part:
                    continue

                ext = self.detect_image_extension(image_part.content_type)
                filename = f"{uuid.uuid4().hex}.{ext}"
                image_path = os.path.join(self.media_dir, filename)

                with open(image_path, "wb") as f:
                    f.write(image_part.blob)

                image_blocks.append(
                    DocumentBlock(
                        type="image",
                        text=None,
                        metadata={
                            "source": "docx_image",
                            "path": image_path,
                            "content_type": image_part.content_type,
                        },
                    )
                )

        return image_blocks

    def detect_image_extension(self, content_type: str) -> str:
        mapping = {
            "image/png": "png",
            "image/jpeg": "jpg",
            "image/jpg": "jpg",
            "image/gif": "gif",
            "image/bmp": "bmp",
            "image/tiff": "tiff",
        }

        return mapping.get(content_type, "bin")
    
    def extract_formulas_from_paragraph(self, paragraph: Paragraph) -> list[DocumentBlock]:
        formula_blocks: list[DocumentBlock] = []

        formulas = paragraph._element.xpath(".//m:oMath | .//m:oMathPara")

        for formula in formulas:
            formula_xml = etree.tostring(
                formula,
                encoding="unicode"
            )

            formula_blocks.append(
                DocumentBlock(
                    type="formula",
                    text="[Формула]",
                    formula_xml=formula_xml,
                    metadata={
                        "source": "docx_formula",
                        "format": "omml"
                    }
                )
            )

        return formula_blocks
    
    def is_list_paragraph(self, paragraph) -> bool:
        p_pr = paragraph._p.pPr

        if p_pr is None:
            return False

        num_pr = p_pr.find(qn("w:numPr"))

        return num_pr is not None


    def get_list_level(self, paragraph: Paragraph) -> int:
        p_pr = paragraph._element.pPr
        if p_pr is None or p_pr.numPr is None or p_pr.numPr.ilvl is None:
            return 0

        return int(p_pr.numPr.ilvl.val)


    def guess_list_marker(self, paragraph: Paragraph) -> str:
        style_name = paragraph.style.name.lower() if paragraph.style else ""

        if "bullet" in style_name or "маркер" in style_name:
            return "•"

        if "number" in style_name or "нумер" in style_name:
            return "1."

        return "•"
    
    def starts_with_manual_bullet(self, text: str) -> bool:
        return text.strip().startswith(("", "−", "-", "–", "—", "•"))
    
    def paragraph_has_page_break(self, paragraph: Paragraph) -> bool:
        return bool(
            paragraph._element.xpath(".//w:br[@w:type='page'] | .//w:lastRenderedPageBreak")
        )
    
    def try_extract_equation_table(self, table) -> DocumentBlock | None:
        if len(table.columns) != 2:
            return None

        first_row = table.rows[0]

        left_cell = first_row.cells[0]
        right_cell = first_row.cells[1]

        left_xml = left_cell._tc.xml
        right_text = right_cell.text or ""

        has_formula = "oMath" in left_xml or "oMathPara" in left_xml
        number = self.extract_formula_number_from_text(right_text)

        if not has_formula:
            return None

        return DocumentBlock(
            type="equation_block",
            text="",
            formula_number=number,
            source_xml_element=deepcopy(table._element),
            metadata={
                "source": "equation_table",
                "number_detected": number is not None,
            },
        )

    def extract_formula_number_from_text(self, text: str) -> int | None:
        match = re.search(r"\((\d+)\)", text or "")

        if not match:
            return None

        return int(match.group(1))
    
    def is_standalone_formula_paragraph(self, paragraph) -> bool:



        inlines = self.extract_paragraph_inlines(paragraph)

        plain_text = "".join(
            inline.text or ""
            for inline in inlines
            if inline.type == "text"
        ).strip()

        formula_count = sum(
            1 for inline in inlines
            if inline.type == "formula"
        )

        text_without_number = re.sub(
            r"\(\s*\d*\s*\)",
            "",
            plain_text,
        ).strip()

        # print("----------------")
        # print(paragraph.text)

        # print("plain_text =", repr(plain_text))
        # print("text_without_number =", repr(text_without_number))

        # for inline in inlines:
        #     print(inline.type, repr(inline.text))

        return (
            formula_count == 1
            and text_without_number == ""
        )
    
    def debug_table(self, table):
        print("\nTABLE DEBUG")
        print("rows:", len(table.rows))
        print("cols:", len(table.columns))

        for r_idx, row in enumerate(table.rows):
            for c_idx, cell in enumerate(row.cells):
                print(f"cell[{r_idx},{c_idx}]:", repr(cell.text))

                xml = cell._tc.xml
                print("has oMath:", "oMath" in xml)
                print("has oMathPara:", "oMathPara" in xml)
                print("xml start:", xml[:500])

    def is_equation_table(self, table) -> bool:
        if len(table.columns) != 2:
            return False

        first_row = table.rows[0]
        left_cell = first_row.cells[0]
        right_cell = first_row.cells[1]

        left_xml = left_cell._tc.xml
        right_text = (right_cell.text or "").strip()

        has_formula = "oMath" in left_xml or "oMathPara" in left_xml

        if not has_formula:
            return False

        # Правая ячейка может быть:
        # (1), (), пустая — всё это считаем номерной ячейкой формулы.
        right_cell_looks_like_number = (
            right_text == ""
            or right_text == "()"
            or re.match(r"^\(\s*\d*\s*\)$", right_text) is not None
        )

        if not right_cell_looks_like_number:
            return False

        # остальные строки, если есть, должны быть пустыми
        for row in table.rows[1:]:
            for cell in row.cells:
                if (cell.text or "").strip():
                    return False

        return True
    
    def extract_equation_table_number(self, table) -> int | None:
        if len(table.columns) < 2:
            return None

        first_row = table.rows[0]
        right_cell = first_row.cells[1]

        return self.extract_formula_number_from_text(right_cell.text)
    
    def extract_formula_number_from_paragraph(
        self,
        paragraph,
    ):
        return self.extract_formula_number_from_text(
            paragraph.text
        )
    
    def is_paragraph_with_trailing_formula(self, paragraph: Paragraph) -> bool:
        inlines = self.extract_paragraph_inlines(paragraph)

        formula_count = sum(1 for inline in inlines if inline.type == "formula")
        if formula_count != 1:
            return False

        plain_text = "".join(
            inline.text or ""
            for inline in inlines
            if inline.type == "text"
        ).strip()

        return bool(plain_text) and plain_text.endswith(":")
    
    def extract_text_before_formula(self, inlines: list[InlineElement]) -> str:
        parts = []

        for inline in inlines:
            if inline.type == "formula":
                break

            if inline.type == "text" and inline.text:
                parts.append(inline.text)

        return "".join(parts).strip()
    
    def extract_first_math_element_from_paragraph(self, paragraph: Paragraph):
        formulas = paragraph._element.xpath(".//m:oMath | .//m:oMathPara")
        if not formulas:
            return None

        return deepcopy(formulas[0])