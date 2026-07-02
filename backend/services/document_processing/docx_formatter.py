import os
from copy import deepcopy
from docx import Document
from docx.shared import Pt, Cm
from docx.shared import RGBColor
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION, WD_SECTION_START
from models import ParsedDocument, DocumentBlock, InlineElement, FormattingOptions
from services.styles.style_config import VKRStyleConfig, TextStyle, TableStyle, ImageStyle
from services.styles.style_resolver import StyleResolver
from docx.shared import Inches
from docx.oxml import parse_xml
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import zipfile
import tempfile
import shutil
import re


class DocxFormatter:

    def __init__(self, style_config: VKRStyleConfig | None = None):
        self.style_config = style_config or VKRStyleConfig()
        self.styles = StyleResolver(self.style_config)

    def create_docx(
        self,
        parsed: ParsedDocument,
        output_path: str,
        options: FormattingOptions | None = None
    ) -> str:
        if options is None:
            options = FormattingOptions()

        doc = Document()
        self.setup_page(doc)
        self.setup_styles(doc)
        self.clear_all_footers(doc)

        if options.add_page_numbers:
            self.setup_simple_page_numbering(doc, options)

        blocks = self.prepare_blocks_with_toc(parsed.blocks, options)

        self.update_nearby_formula_references(blocks)
        self.equation_counter = 1

        previous_block = None

        for block in blocks:
            self.add_block(
                doc,
                block,
                previous_block=previous_block,
            )
            previous_block = block

        doc.save(output_path)

        if parsed.source_docx_path:
            self.copy_numbering_xml(parsed.source_docx_path, output_path)

        return output_path

    def setup_page(self, doc: Document):
        page = self.style_config.page

        section = doc.sections[0]
        section.top_margin = Cm(page.top_margin_cm)
        section.bottom_margin = Cm(page.bottom_margin_cm)
        section.left_margin = Cm(page.left_margin_cm)
        section.right_margin = Cm(page.right_margin_cm)

    def get_alignment(self, value: str):
        mapping = {
            "left": WD_ALIGN_PARAGRAPH.LEFT,
            "center": WD_ALIGN_PARAGRAPH.CENTER,
            "right": WD_ALIGN_PARAGRAPH.RIGHT,
            "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
        }

        return mapping.get(value, WD_ALIGN_PARAGRAPH.JUSTIFY)
    
    def apply_paragraph_style(self, paragraph, style: TextStyle):
        paragraph.alignment = self.get_alignment(style.alignment)

        paragraph.paragraph_format.first_line_indent = Cm(style.first_line_indent_cm)
        paragraph.paragraph_format.left_indent = Cm(style.left_indent_cm)
        paragraph.paragraph_format.right_indent = Cm(style.right_indent_cm)

        paragraph.paragraph_format.line_spacing = style.line_spacing
        paragraph.paragraph_format.space_before = Pt(style.space_before_pt)
        paragraph.paragraph_format.space_after = Pt(style.space_after_pt)

        paragraph.paragraph_format.page_break_before = style.page_break_before
        paragraph.paragraph_format.keep_with_next = style.keep_with_next
        paragraph.paragraph_format.keep_together = style.keep_lines_together


    def apply_run_style(self, run, style: TextStyle):
        run.font.name = style.font_name
        run.font.size = Pt(style.font_size)
        run.bold = style.bold
        run.italic = style.italic
        run.underline = style.underline

        if getattr(style, "font_color", None):
            run.font.color.rgb = RGBColor.from_string(style.font_color)

    def setup_styles(self, doc: Document):
        styles = doc.styles

        self.apply_style_to_builtin_style(
            styles["Normal"],
            self.style_config.normal,
        )

        heading_map = {
            "Heading 1": self.style_config.headings.chapter,
            "Heading 2": self.style_config.headings.section,
            "Heading 3": self.style_config.headings.subsection,
        }

        for style_name, text_style in heading_map.items():
            self.apply_style_to_builtin_style(styles[style_name], text_style)

    def apply_style_to_builtin_style(self, builtin_style, style: TextStyle):
        builtin_style.font.name = style.font_name
        builtin_style.font.size = Pt(style.font_size)
        builtin_style.font.bold = style.bold
        builtin_style.font.italic = style.italic
        builtin_style.font.underline = style.underline

        builtin_style.paragraph_format.first_line_indent = Cm(style.first_line_indent_cm)
        builtin_style.paragraph_format.left_indent = Cm(style.left_indent_cm)
        builtin_style.paragraph_format.right_indent = Cm(style.right_indent_cm)
        builtin_style.paragraph_format.line_spacing = style.line_spacing
        builtin_style.paragraph_format.space_before = Pt(style.space_before_pt)
        builtin_style.paragraph_format.space_after = Pt(style.space_after_pt)

    def add_block(self, doc: Document, block: DocumentBlock, previous_block: DocumentBlock | None = None):
        if block.type == "heading":
            self.add_heading(doc, block, previous_block=previous_block)
        elif block.type == "list_item":
            self.add_list_item(doc, block)
        elif block.type == "figure_caption":
            self.add_caption(doc, block.text or "", "figure_caption")
        elif block.type == "table_caption":
            self.add_caption(doc, block.text or "", "table_caption")
        elif block.type == "table":
            self.add_table(doc, block)
        elif block.type == "image":
            self.add_image(doc, block)
        elif block.type == "formula":
            self.add_equation_paragraph(doc, block)
        elif block.type == "page_break":
            doc.add_page_break()
        elif block.type == "reference":
            self.add_reference(doc, block)
        elif block.type == "toc":
            self.add_table_of_contents(doc)
        elif block.type == "equation_block":
            self.add_equation_block(doc, block)
        else:
            self.add_paragraph(doc, block.text or "", block)
        

    def add_heading(self, doc: Document, block: DocumentBlock, previous_block: DocumentBlock | None = None):
        level = block.level or 1
        style = self.styles.for_block(
            "heading",
            level=level,
            role=block.role,
        )

        paragraph = doc.add_paragraph(style=f"Heading {min(level, 3)}")
        self.apply_paragraph_style(paragraph, style)

        if (
            previous_block
            and previous_block.type == "heading"
            and style.space_before_if_after_heading_pt is not None
        ):
            paragraph.paragraph_format.space_before = Pt(
                style.space_before_if_after_heading_pt
            )

        text = block.text or ""
        if style.uppercase:
            text = text.upper()

        run = paragraph.add_run(text)
        self.apply_run_style(run, style)

    def add_paragraph(self, doc: Document, text: str, block: DocumentBlock | None = None):
        style = self.styles.for_block("paragraph")

        if block and block.metadata.get("has_formula") and block.source_xml_element is not None:
            self.add_source_paragraph_with_formula(doc, block)
            return

        paragraph = doc.add_paragraph(style="Normal")
        self.force_plain_paragraph_xml(paragraph)
        self.apply_paragraph_style(paragraph, style)

        # Для обычных абзацев, которые пришли из DOCX,
        # не используем inlines, если в них нет формул.
        # Это предотвращает наследование/дублирование после списков.
        has_formula_inline = bool(
            block
            and block.inlines
            and any(inline.type == "formula" for inline in block.inlines)
        )

        if block and block.inlines and has_formula_inline:
            self.add_inlines_to_paragraph(paragraph, block.inlines, style)
        else:
            run = paragraph.add_run(text)
            self.apply_run_style(run, style)

    def add_source_paragraph_with_formula(self, doc: Document, block: DocumentBlock):
        style = self.styles.for_block("paragraph")

        source_p = deepcopy(block.source_xml_element)
        self.remove_sectpr_from_element(source_p)
        self.remove_numbering_from_xml_element(source_p)

        self.append_block_to_body(doc, source_p)

        paragraph = doc.paragraphs[-1]
        paragraph.style = doc.styles["Normal"]

        self.force_plain_paragraph_xml(paragraph)
        self.apply_paragraph_style(paragraph, style)

        for run in paragraph.runs:
            self.apply_run_style(run, style)

    def apply_numbering(self, paragraph, num_id: int, level: int = 0):
        p_pr = paragraph._p.get_or_add_pPr()

        num_pr = p_pr.find(qn("w:numPr"))
        if num_pr is None:
            num_pr = OxmlElement("w:numPr")
            p_pr.append(num_pr)

        ilvl = OxmlElement("w:ilvl")
        ilvl.set(qn("w:val"), str(level))

        num_id_el = OxmlElement("w:numId")
        num_id_el.set(qn("w:val"), str(num_id))

        num_pr.append(ilvl)
        num_pr.append(num_id_el)

    def add_list_item(self, doc: Document, block: DocumentBlock):
        style = self.styles.for_block("list_item")
        list_type = block.metadata.get("list_type", "bullet")

        if block.source_xml_element is not None and not self.is_generated_list_item(block):
            source_p = deepcopy(block.source_xml_element)
            self.remove_sectpr_from_element(source_p)
            self.append_block_to_body(doc, source_p)

            paragraph = doc.paragraphs[-1]
            self.apply_paragraph_style(paragraph, style)

            for run in paragraph.runs:
                self.apply_run_style(run, style)

            return

        paragraph = doc.add_paragraph(style="Normal")
        self.remove_numbering_from_paragraph(paragraph)
        self.apply_paragraph_style(paragraph, style)

        if list_type == "number":
            self.apply_numbering(
                paragraph,
                num_id=self.style_config.numbering.number_num_id,
                level=self.style_config.numbering.level,
            )
        else:
            self.apply_numbering(
                paragraph,
                num_id=self.style_config.numbering.bullet_num_id,
                level=self.style_config.numbering.level,
            )

        run = paragraph.add_run(block.text or "")
        self.apply_run_style(run, style)

    def add_caption(self, doc: Document, text: str, block_type: str):
        style = self.styles.for_block(block_type)

        paragraph = doc.add_paragraph(style="Normal")
        self.apply_paragraph_style(paragraph, style)

        run = paragraph.add_run(text)
        self.apply_run_style(run, style)

    def get_table_alignment(self, value: str):
        mapping = {
            "left": WD_TABLE_ALIGNMENT.LEFT,
            "center": WD_TABLE_ALIGNMENT.CENTER,
            "right": WD_TABLE_ALIGNMENT.RIGHT,
        }

        return mapping.get(value, WD_TABLE_ALIGNMENT.LEFT)


    def add_table(self, doc: Document, block: DocumentBlock):
        table_style = self.style_config.table

        if block.metadata.get("is_equation_table"):
            self.add_equation_source_table(doc, block)
            return

        if table_style.spacing_before_pt > 0:
            self.add_table_spacing_before(doc)

        if block.source_xml_element is not None:
            self.add_source_table(doc, block)

            if table_style.spacing_after_pt > 0:
                self.add_table_spacing_after(doc)

            return

        rows = block.rows or []

        if not rows:
            return

        table = doc.add_table(rows=len(rows), cols=len(rows[0]))
        table.style = table_style.style_name
        table.alignment = self.get_table_alignment(table_style.alignment)

        for row_idx, row in enumerate(rows):
            for col_idx, cell_data in enumerate(row):
                cell = table.cell(row_idx, col_idx)
                cell.text = ""

                cell_blocks = cell_data.get("blocks", [])

                for cell_block in cell_blocks:
                    paragraph = cell.add_paragraph()
                    self.apply_table_paragraph_style(paragraph, table_style)

                    inlines = [
                        InlineElement(**item)
                        for item in cell_block.get("inlines", [])
                    ]

                    self.add_inlines_to_table_paragraph(
                        paragraph,
                        inlines,
                        table_style,
                    )

        if table_style.spacing_after_pt > 0:
            self.add_table_spacing_after(doc)

    def apply_table_paragraph_style(self, paragraph, style: TableStyle):
        paragraph.alignment = self.get_alignment(style.alignment)
        paragraph.paragraph_format.line_spacing = style.line_spacing
        paragraph.paragraph_format.space_before = Pt(style.space_before_pt)
        paragraph.paragraph_format.space_after = Pt(style.space_after_pt)


    def apply_table_run_style(self, run, style: TableStyle):
        run.font.name = style.font_name
        run.font.size = Pt(style.font_size)

        if getattr(style, "font_color", None):
            run.font.color.rgb = RGBColor.from_string(style.font_color)


    def add_inlines_to_table_paragraph(self, paragraph, inlines, style: TableStyle):
        for inline in inlines:
            if inline.type == "text":
                run = paragraph.add_run(inline.text or "")
                self.apply_table_run_style(run, style)

            elif inline.type == "formula":
                try:
                    if inline.formula_element is not None:
                        paragraph._p.append(deepcopy(inline.formula_element))
                    elif inline.formula_xml:
                        paragraph._p.append(parse_xml(inline.formula_xml))
                    else:
                        paragraph.add_run("[Формула]")
                except Exception as e:
                    print("FORMULA INSERT ERROR:", e)
                    paragraph.add_run("[Формула]")
    
    def add_source_table(self, doc: Document, block: DocumentBlock):
        if block.source_xml_element is None:
            return

        table_style = self.style_config.table

        source_tbl = deepcopy(block.source_xml_element)
        self.remove_sectpr_from_element(source_tbl)
        self.append_block_to_body(doc, source_tbl)

        table = doc.tables[-1]
        table.style = table_style.style_name
        table.alignment = self.get_table_alignment(table_style.alignment)
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    self.apply_table_paragraph_style(paragraph, table_style)

                    for run in paragraph.runs:
                        self.apply_table_run_style(run, table_style)


    def add_image(self, doc: Document, block: DocumentBlock):
        image_style = self.style_config.image
        image_path = block.metadata.get("path")

        if not image_path or not os.path.exists(image_path):
            return

        paragraph = doc.add_paragraph()
        paragraph.alignment = self.get_alignment(image_style.alignment)

        run = paragraph.add_run()
        run.add_picture(image_path, width=Inches(image_style.width_inches))

    def add_formula_placeholder(self, doc: Document, block: DocumentBlock):
        style = self.styles.for_block("formula")

        paragraph = doc.add_paragraph(style="Normal")
        self.apply_paragraph_style(paragraph, style)

        run = paragraph.add_run(block.text or "[Формула]")
        self.apply_run_style(run, style)


    def add_formula(self, doc: Document, block: DocumentBlock):
        style = self.styles.for_block("formula")
        formula_xml = block.formula_xml

        if not formula_xml:
            self.add_formula_placeholder(doc, block)
            return

        paragraph = doc.add_paragraph(style="Normal")
        self.apply_paragraph_style(paragraph, style)

        try:
            formula_element = parse_xml(formula_xml)
            paragraph._p.append(deepcopy(formula_element))
        except Exception:
            self.add_formula_placeholder(doc, block)

    def add_inlines_to_paragraph(self, paragraph, inlines, style: TextStyle):
        for inline in inlines:
            if inline.type == "text":
                run = paragraph.add_run(inline.text or "")
                self.apply_run_style(run, style)

            elif inline.type == "formula":
                try:
                    if inline.formula_element is not None:
                        paragraph._p.append(deepcopy(inline.formula_element))
                    elif inline.formula_xml:
                        paragraph._p.append(parse_xml(inline.formula_xml))
                    else:
                        paragraph.add_run("[Формула]")

                except Exception as e:
                    print("FORMULA INSERT ERROR:", e)
                    paragraph.add_run("[Формула]")


    def append_block_to_body(self, doc: Document, element):
        body = doc.element.body
        sect_pr = body.sectPr

        if sect_pr is not None:
            body.insert(body.index(sect_pr), element)
        else:
            body.append(element)

    def copy_numbering_xml(self, source_docx: str, target_docx: str):
        with zipfile.ZipFile(source_docx, "r") as source_zip:
            if "word/numbering.xml" not in source_zip.namelist():
                return

            numbering_xml = source_zip.read("word/numbering.xml")

        temp_path = target_docx + ".tmp"

        with zipfile.ZipFile(target_docx, "r") as zin:
            with zipfile.ZipFile(temp_path, "w", zipfile.ZIP_DEFLATED) as zout:
                for item in zin.infolist():
                    if item.filename == "word/numbering.xml":
                        zout.writestr(item, numbering_xml)
                    else:
                        zout.writestr(item, zin.read(item.filename))

                if "word/numbering.xml" not in zin.namelist():
                    zout.writestr("word/numbering.xml", numbering_xml)

        shutil.move(temp_path, target_docx)


    def setup_page_numbering(self, doc: Document, options: FormattingOptions):
        if not options.add_page_numbers:
            return

        section = doc.sections[0]

        if options.page_numbers_start_page <= 1:
            #self.add_page_number_to_footer(section.footer)
            self.set_page_number_start(section, options.page_number_start_value)
        else:
            section.different_first_page_header_footer = True


    def add_page_number_to_footer(self, footer):
        style = self.style_config.page_number

        paragraph = (
            footer.paragraphs[0]
            if footer.paragraphs
            else footer.add_paragraph()
        )

        paragraph.clear()
        paragraph.alignment = self.get_alignment(style.alignment)

        run = paragraph.add_run()

        r_pr = OxmlElement("w:rPr")

        r_fonts = OxmlElement("w:rFonts")
        r_fonts.set(qn("w:ascii"), style.font_name)
        r_fonts.set(qn("w:hAnsi"), style.font_name)
        r_fonts.set(qn("w:cs"), style.font_name)

        size = OxmlElement("w:sz")
        size.set(qn("w:val"), str(style.font_size * 2))

        color = OxmlElement("w:color")
        color.set(qn("w:val"), style.color)

        r_pr.append(r_fonts)
        r_pr.append(size)
        r_pr.append(color)

        if style.bold:
            r_pr.append(OxmlElement("w:b"))

        if style.italic:
            r_pr.append(OxmlElement("w:i"))

        run._r.append(r_pr)

        fld_char_begin = OxmlElement("w:fldChar")
        fld_char_begin.set(qn("w:fldCharType"), "begin")

        instr_text = OxmlElement("w:instrText")
        instr_text.set(qn("xml:space"), "preserve")
        instr_text.text = "PAGE"

        fld_char_separate = OxmlElement("w:fldChar")
        fld_char_separate.set(qn("w:fldCharType"), "separate")

        placeholder = OxmlElement("w:t")
        placeholder.text = "1"

        fld_char_end = OxmlElement("w:fldChar")
        fld_char_end.set(qn("w:fldCharType"), "end")

        run._r.append(fld_char_begin)
        run._r.append(instr_text)
        run._r.append(fld_char_separate)
        run._r.append(placeholder)
        run._r.append(fld_char_end)

    def set_page_number_start(self, section, start_value: int):
        sect_pr = section._sectPr
        pg_num_type = sect_pr.find(qn("w:pgNumType"))

        if pg_num_type is None:
            pg_num_type = OxmlElement("w:pgNumType")
            sect_pr.append(pg_num_type)

        pg_num_type.set(qn("w:start"), str(start_value))

    def start_numbered_section(self, doc: Document, start_value: int = 1):
        section = doc.add_section(WD_SECTION_START.NEW_PAGE)

        section.footer.is_linked_to_previous = False
        section.header.is_linked_to_previous = False

        self.add_page_number_to_footer(section.footer)
        self.set_page_number_start(section, start_value)

    def clear_all_footers(self, doc: Document):
        for section in doc.sections:
            for footer in [
                section.footer,
                section.first_page_footer,
                section.even_page_footer,
            ]:
                for paragraph in footer.paragraphs:
                    paragraph.clear()

    def remove_sectpr_from_element(self, element):
        sect_prs = element.xpath(".//w:sectPr")
        for sect_pr in sect_prs:
            parent = sect_pr.getparent()
            if parent is not None:
                parent.remove(sect_pr)


    def add_conditional_page_numbering(self, doc: Document, options: FormattingOptions):
        section = doc.sections[0]
        footer = section.footer

        paragraph = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
        paragraph.clear()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

        offset = options.page_numbers_start_page - options.page_number_start_value

        if offset == 0:
            visible_expr = "{ PAGE }"
        else:
            visible_expr = f"{{ = {{ PAGE }} - {offset} }}"

        field_code = (
            f'IF {{ PAGE }} < {options.page_numbers_start_page} '
            f'"" "{visible_expr}"'
        )

        fld_simple = OxmlElement("w:fldSimple")
        fld_simple.set(qn("w:instr"), field_code)

        run = OxmlElement("w:r")
        text = OxmlElement("w:t")
        text.text = ""

        run.append(text)
        fld_simple.append(run)
        paragraph._p.append(fld_simple)

    def setup_simple_page_numbering(self, doc: Document, options: FormattingOptions):
        section = doc.sections[0]

        if options.page_numbers_start_page == 2:
            section.different_first_page_header_footer = True

        self.add_page_number_to_footer(section.footer)
        self.set_page_number_start(section, options.page_number_start_value)

    def prepare_blocks_with_toc(
        self,
        blocks: list[DocumentBlock],
        options: FormattingOptions,
    ) -> list[DocumentBlock]:
        if not options.add_table_of_contents:
            return blocks

        result: list[DocumentBlock] = []
        toc_inserted = False

        for block in blocks:
            is_toc_heading = (
                block.type == "heading"
                and (block.text or "").strip().upper() == "СОДЕРЖАНИЕ"
            )

            if is_toc_heading:
                if not toc_inserted:
                    result.append(
                        DocumentBlock(
                            type="toc",
                            text="СОДЕРЖАНИЕ",
                            level=1,
                            role="structural",
                            metadata={
                                "generated": False,
                                "source": "existing_toc_heading",
                            },
                        )
                    )
                    toc_inserted = True

                # Сам старый heading "СОДЕРЖАНИЕ" не добавляем,
                # потому что add_table_of_contents сам создаёт заголовок.
                continue

            result.append(block)

        if toc_inserted:
            return result

        toc_block = DocumentBlock(
            type="toc",
            text="СОДЕРЖАНИЕ",
            level=1,
            role="structural",
            metadata={
                "generated": True,
            },
        )

        final_result: list[DocumentBlock] = []
        inserted_before_intro = False

        for block in result:
            is_intro = (
                block.type == "heading"
                and (block.text or "").strip().upper() == "ВВЕДЕНИЕ"
            )

            if is_intro and not inserted_before_intro:
                final_result.append(toc_block)
                inserted_before_intro = True

            final_result.append(block)

        if not inserted_before_intro:
            final_result.insert(0, toc_block)

        return final_result

    def add_table_of_contents(self, doc: Document):
        doc.add_page_break()

        title_style = self.style_config.toc.title

        title = doc.add_paragraph()
        self.apply_paragraph_style(title, title_style)

        title_text = "СОДЕРЖАНИЕ"
        if title_style.uppercase:
            title_text = title_text.upper()

        run = title.add_run(title_text)
        self.apply_run_style(run, title_style)

        paragraph = doc.add_paragraph()
        run = paragraph.add_run()

        fld_char_begin = OxmlElement("w:fldChar")
        fld_char_begin.set(qn("w:fldCharType"), "begin")

        instr_text = OxmlElement("w:instrText")
        instr_text.set(qn("xml:space"), "preserve")
        instr_text.text = r'TOC \o "1-3" \h \z \u'

        fld_char_separate = OxmlElement("w:fldChar")
        fld_char_separate.set(qn("w:fldCharType"), "separate")

        placeholder = OxmlElement("w:t")
        placeholder.text = "Обновите поле для формирования содержания."

        fld_char_end = OxmlElement("w:fldChar")
        fld_char_end.set(qn("w:fldCharType"), "end")

        run._r.append(fld_char_begin)
        run._r.append(instr_text)
        run._r.append(fld_char_separate)
        run._r.append(placeholder)
        run._r.append(fld_char_end)

        doc.add_page_break()

    def add_reference(self, doc: Document, block: DocumentBlock):
        style = self.styles.for_block("reference")

        paragraph = doc.add_paragraph(style="Normal")
        self.apply_paragraph_style(paragraph, style)

        run = paragraph.add_run(block.text or "")
        self.apply_run_style(run, style)

    def add_table_spacing_before(self, doc: Document):
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = self.style_config.normal.line_spacing
        p.paragraph_format.space_after = Pt(0)


    def add_table_spacing_after(self, doc: Document):
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = self.style_config.normal.line_spacing
        p.paragraph_format.space_after = Pt(0)

    def remove_numbering_from_paragraph(self, paragraph):
        p_pr = paragraph._p.get_or_add_pPr()
        num_pr = p_pr.find(qn("w:numPr"))

        if num_pr is not None:
            p_pr.remove(num_pr)

    def remove_numbering_from_xml_element(self, element):
        num_prs = element.xpath(".//w:numPr")

        for num_pr in num_prs:
            parent = num_pr.getparent()
            if parent is not None:
                parent.remove(num_pr)

    def create_custom_bullet_abstract_numbering(self, doc: Document):
        numbering = doc.part.numbering_part.element

        abstract_num = OxmlElement("w:abstractNum")
        abstract_num.set(qn("w:abstractNumId"), str(self.custom_bullet_abstract_num_id))

        multi_level_type = OxmlElement("w:multiLevelType")
        multi_level_type.set(qn("w:val"), "hybridMultilevel")

        lvl = OxmlElement("w:lvl")
        lvl.set(qn("w:ilvl"), "0")

        start = OxmlElement("w:start")
        start.set(qn("w:val"), "1")

        num_fmt = OxmlElement("w:numFmt")
        num_fmt.set(qn("w:val"), "bullet")

        lvl_text = OxmlElement("w:lvlText")
        lvl_text.set(qn("w:val"), self.style_config.list_item.bullet_character)

        lvl_jc = OxmlElement("w:lvlJc")
        lvl_jc.set(qn("w:val"), "left")

        p_pr = OxmlElement("w:pPr")

        ind = OxmlElement("w:ind")
        ind.set(qn("w:left"), "720")
        ind.set(qn("w:hanging"), "360")

        p_pr.append(ind)

        r_pr = OxmlElement("w:rPr")

        r_fonts = OxmlElement("w:rFonts")
        r_fonts.set(qn("w:ascii"), self.style_config.list_item.bullet_font_name)
        r_fonts.set(qn("w:hAnsi"), self.style_config.list_item.bullet_font_name)
        r_fonts.set(qn("w:hint"), "default")

        r_pr.append(r_fonts)

        lvl.append(start)
        lvl.append(num_fmt)
        lvl.append(lvl_text)
        lvl.append(lvl_jc)
        lvl.append(p_pr)
        lvl.append(r_pr)

        abstract_num.append(multi_level_type)
        abstract_num.append(lvl)

        numbering.append(abstract_num)


    def create_custom_number_abstract_numbering(self, doc: Document):
        numbering = doc.part.numbering_part.element

        abstract_num = OxmlElement("w:abstractNum")
        abstract_num.set(qn("w:abstractNumId"), str(self.custom_number_abstract_num_id))

        multi_level_type = OxmlElement("w:multiLevelType")
        multi_level_type.set(qn("w:val"), "hybridMultilevel")

        lvl = OxmlElement("w:lvl")
        lvl.set(qn("w:ilvl"), "0")

        start = OxmlElement("w:start")
        start.set(qn("w:val"), "1")

        num_fmt = OxmlElement("w:numFmt")
        num_fmt.set(qn("w:val"), "decimal")

        lvl_text = OxmlElement("w:lvlText")
        lvl_text.set(qn("w:val"), "%1.")

        lvl_jc = OxmlElement("w:lvlJc")
        lvl_jc.set(qn("w:val"), "left")

        p_pr = OxmlElement("w:pPr")

        ind = OxmlElement("w:ind")
        ind.set(qn("w:left"), "720")
        ind.set(qn("w:hanging"), "360")

        p_pr.append(ind)

        lvl.append(start)
        lvl.append(num_fmt)
        lvl.append(lvl_text)
        lvl.append(lvl_jc)
        lvl.append(p_pr)

        abstract_num.append(multi_level_type)
        abstract_num.append(lvl)

        numbering.append(abstract_num)


    def create_custom_num_instance(self, doc: Document, abstract_num_id: int) -> int:
        numbering = doc.part.numbering_part.element

        self.next_custom_num_id += 1
        num_id = self.next_custom_num_id

        num = OxmlElement("w:num")
        num.set(qn("w:numId"), str(num_id))

        abstract_num_id_el = OxmlElement("w:abstractNumId")
        abstract_num_id_el.set(qn("w:val"), str(abstract_num_id))

        num.append(abstract_num_id_el)
        numbering.append(num)

        return num_id
    
    def is_generated_list_item(self, block: DocumentBlock) -> bool:
        metadata = block.metadata or {}

        return bool(
            metadata.get("detected_from_text")
            or metadata.get("detected_from_context")
            or metadata.get("created_on_frontend")
            or metadata.get("generated")
        )
    
    def add_source_paragraph_with_formula(self, doc: Document, block: DocumentBlock):
        style = self.styles.for_block("paragraph")

        source_p = deepcopy(block.source_xml_element)
        self.remove_sectpr_from_element(source_p)
        self.remove_numbering_from_xml_element(source_p)

        self.append_block_to_body(doc, source_p)

        paragraph = doc.paragraphs[-1]
        paragraph.style = doc.styles["Normal"]

        self.remove_numbering_from_paragraph(paragraph)
        self.apply_paragraph_style(paragraph, style)

        for run in paragraph.runs:
            self.apply_run_style(run, style)

    def debug_paragraph_numbering(self, paragraph):
        print("TEXT:", paragraph.text)
        print("STYLE:", paragraph.style.name if paragraph.style else None)

        p_pr = paragraph._p.pPr
        if p_pr is None:
            print("NO pPr")
            return

        num_pr = p_pr.find(qn("w:numPr"))
        if num_pr is not None:
            print("NUMPR:")
            print(num_pr.xml)

        p_style = p_pr.find(qn("w:pStyle"))
        if p_style is not None:
            print("PSTYLE:", p_style.get(qn("w:val")))


    def force_plain_paragraph_xml(self, paragraph):
        p_pr = paragraph._p.get_or_add_pPr()

        for num_pr in p_pr.findall(qn("w:numPr")):
            p_pr.remove(num_pr)

        for p_style in p_pr.findall(qn("w:pStyle")):
            p_pr.remove(p_style)

        p_style = OxmlElement("w:pStyle")
        p_style.set(qn("w:val"), "Normal")
        p_pr.insert(0, p_style)

    def add_equation_block(self, doc: Document, block: DocumentBlock):
        expected_number = self.equation_counter
        existing_number = block.formula_number

        style = self.style_config.formula

        if (
            style.renumber_existing
            or existing_number is None
            or existing_number != expected_number
        ):
            number = expected_number
        else:
            number = existing_number

        self.equation_counter += 1

        if block.source_xml_element is not None:
            table_xml = deepcopy(block.source_xml_element)
            self.remove_sectpr_from_element(table_xml)

            self.update_equation_table_number(table_xml, number)

            self.append_block_to_body(doc, table_xml)
            return

        self.add_generated_equation_table(doc, block, number)

    def remove_table_borders(self, table):
        tbl = table._tbl
        tbl_pr = tbl.tblPr

        borders = tbl_pr.first_child_found_in("w:tblBorders")

        if borders is None:
            borders = OxmlElement("w:tblBorders")
            tbl_pr.append(borders)

        for border_name in ["top", "left", "bottom", "right", "insideH", "insideV"]:
            border = borders.find(qn(f"w:{border_name}"))

            if border is None:
                border = OxmlElement(f"w:{border_name}")
                borders.append(border)

            border.set(qn("w:val"), "nil")

    def update_equation_table_number(self, table_xml, number: int):
        rows = table_xml.xpath(".//*[local-name()='tr']")

        if not rows:
            return

        first_row = rows[0]
        cells = first_row.xpath("./*[local-name()='tc']")

        if len(cells) < 2:
            return

        number_cell = cells[1]

        texts = number_cell.xpath(".//*[local-name()='t']")

        if texts:
            texts[0].text = f"({number})"

            for extra_text in texts[1:]:
                extra_text.text = ""

            return

        paragraphs = number_cell.xpath(".//*[local-name()='p']")

        if not paragraphs:
            return

        p = paragraphs[0]

        r = OxmlElement("w:r")
        t = OxmlElement("w:t")
        t.text = f"({number})"

        r.append(t)
        p.append(r)

    def add_generated_equation_table(
        self,
        doc: Document,
        block: DocumentBlock,
        number: int,
    ):
        style = self.style_config.formula

        table = doc.add_table(rows=1, cols=2)
        table.autofit = False
        self.remove_table_borders(table)

        left_cell = table.cell(0, 0)
        right_cell = table.cell(0, 1)

        left_cell.width = Cm(style.formula_column_width_cm)
        right_cell.width = Cm(style.number_column_width_cm)

        left_p = left_cell.paragraphs[0]
        left_p.alignment = self.get_alignment("center")

        run = left_p.add_run(block.text or "[Формула]")
        self.apply_run_style(run, style)

        right_p = right_cell.paragraphs[0]
        right_p.alignment = self.get_alignment(style.number_alignment)

        run = right_p.add_run(f"({number})")
        self.apply_run_style(run, style)

    def add_equation_source_table(self, doc: Document, block: DocumentBlock):
        expected_number = self.equation_counter
        existing_number = block.metadata.get("formula_number")

        style = self.style_config.formula

        if (
            style.renumber_existing
            or existing_number is None
            or existing_number != expected_number
        ):
            number = expected_number
        else:
            number = existing_number

        self.equation_counter += 1

        source_table = deepcopy(block.source_xml_element)
        math = self.extract_math_from_table_xml(source_table)

        self.add_generated_formula_table(doc, math, number)

    def add_equation_paragraph(self, doc: Document, block: DocumentBlock):
        expected_number = self.equation_counter
        existing_number = block.metadata.get("formula_number")

        style = self.style_config.formula

        if (
            style.renumber_existing
            or existing_number is None
            or existing_number != expected_number
        ):
            number = expected_number
        else:
            number = existing_number

        self.equation_counter += 1

        paragraph_xml = deepcopy(block.source_xml_element)
        math = self.extract_math_from_paragraph(paragraph_xml)

        self.add_generated_formula_table(doc, math, number)

    def update_equation_paragraph_number(
        self,
        paragraph_xml,
        number: int,
    ):
        texts = paragraph_xml.xpath(".//*[local-name()='t']")

        for text in texts:
            value = text.text or ""

            new = re.sub(
                r"\(\s*\d*\s*\)",
                f"({number})",
                value,
            )

            if new != value:
                text.text = new
                return

        # если номера нет — добавить его в конец

        run = OxmlElement("w:r")
        t = OxmlElement("w:t")
        t.text = f" ({number})"

        run.append(t)

        paragraph_xml.append(run)

    
    def extract_math_from_paragraph(self, paragraph_xml):
        math = paragraph_xml.xpath(
            ".//*[local-name()='oMathPara' or local-name()='oMath']"
        )

        if not math:
            return None

        return deepcopy(math[0])
    
    def extract_math_from_table_xml(self, table_xml):
        math = table_xml.xpath(
            ".//*[local-name()='oMathPara' or local-name()='oMath']"
        )

        if not math:
            return None

        return deepcopy(math[0])
    
    def add_generated_formula_table(self, doc: Document, math_element, number: int):
        style = self.style_config.formula
        page = self.style_config.page

        usable_width = (
            page.page_width_cm
            - page.left_margin_cm
            - page.right_margin_cm
        )

        right_width = style.number_column_width_cm
        left_width = usable_width - right_width

        self.add_table_spacing_before(doc)

        table = doc.add_table(rows=1, cols=2)
        table.autofit = False
        table.allow_autofit = False

        self.remove_table_borders(table)

        left_cell = table.cell(0, 0)
        right_cell = table.cell(0, 1)

        left_cell.width = Cm(left_width)
        right_cell.width = Cm(right_width)

        left_p = left_cell.paragraphs[0]
        left_p.alignment = self.get_alignment("center")
        left_p.paragraph_format.first_line_indent = Cm(0)
        left_p.paragraph_format.line_spacing = style.line_spacing
        left_p.paragraph_format.space_before = Pt(0)
        left_p.paragraph_format.space_after = Pt(0)

        if math_element is not None:
            left_p._p.append(deepcopy(math_element))
        else:
            run = left_p.add_run("[Формула]")
            self.apply_run_style(run, style)

        right_p = right_cell.paragraphs[0]
        right_p.alignment = self.get_alignment("right")
        right_p.paragraph_format.first_line_indent = Cm(0)
        right_p.paragraph_format.line_spacing = style.line_spacing
        right_p.paragraph_format.space_before = Pt(0)
        right_p.paragraph_format.space_after = Pt(0)

        run = right_p.add_run(f"({number})")
        self.apply_run_style(run, style)

        self.add_table_spacing_after(doc)

    def get_formula_reference_target_indexes(
        self,
        blocks: list[DocumentBlock],
        formula_index: int,
        window_before: int = 4,
    ) -> list[int]:
        result = []

        # 1. До формулы: максимум 4 текстовых блока назад
        before_count = 0
        i = formula_index - 1

        while i >= 0 and before_count < window_before:
            block = blocks[i]

            if self.is_section_boundary(block):
                break

            if self.is_text_reference_block(block):
                result.append(i)
                before_count += 1

            i -= 1

        # 2. После формулы: все текстовые блоки до следующей главы/раздела
        i = formula_index + 1

        while i < len(blocks):
            block = blocks[i]

            if self.is_section_boundary(block):
                break

            if self.is_text_reference_block(block):
                result.append(i)

            i += 1

        return result
    
    def update_nearby_formula_references(
        self,
        blocks: list[DocumentBlock],
        window_before: int = 4,
    ):
        formulas = []
        counter = 1

        for index, block in enumerate(blocks):
            if not self.is_numbered_formula_block(block):
                continue

            old_number = self.get_existing_formula_number(block)
            new_number = counter
            counter += 1

            if old_number is None or old_number == new_number:
                continue

            formulas.append({
                "index": index,
                "old": f"({old_number})",
                "new": f"({new_number})",
                "placeholder": f"__FORMULA_REF_{index}_{old_number}_TO_{new_number}__",
            })

        # 1. Сначала ссылки прямо ДО формул — приоритетные
        locked_blocks = set()

        for formula in formulas:
            before_indexes = self.get_text_blocks_before_formula(
                blocks,
                formula["index"],
                window_before,
            )

            for block_index in before_indexes:
                block = blocks[block_index]

                if self.block_contains_text(block, formula["old"]):
                    self.replace_text_in_block(
                        block,
                        formula["old"],
                        formula["placeholder"],
                    )
                    locked_blocks.add(block_index)

        # 2. Потом ссылки ПОСЛЕ формул внутри текущей главы
        for formula in formulas:
            after_indexes = self.get_text_blocks_after_formula_in_allowed_sections(
                blocks,
                formula["index"],
            )

            for block_index in after_indexes:
                if block_index in locked_blocks:
                    continue

                block = blocks[block_index]

                self.replace_text_in_block(
                    block,
                    formula["old"],
                    formula["placeholder"],
                )

        # 3. Финальная замена placeholders на новые номера
        for formula in formulas:
            for block in blocks:
                self.replace_text_in_block(
                    block,
                    formula["placeholder"],
                    formula["new"],
                )

    def is_numbered_formula_block(self, block: DocumentBlock) -> bool:
        return (
            block.type == "formula"
            or (
                block.type == "table"
                and block.metadata.get("is_equation_table")
            )
        )
    
    def get_existing_formula_number(self, block: DocumentBlock) -> int | None:
        if block.type == "formula":
            return block.metadata.get("formula_number")

        if block.type == "table" and block.metadata.get("is_equation_table"):
            return block.metadata.get("formula_number")

        return None
    
    def replace_formula_reference_near_block(
        self,
        blocks: list[DocumentBlock],
        formula_index: int,
        old_number: int,
        new_number: int,
        window_size: int = 4,
    ):
        target_indexes = self.get_formula_reference_target_indexes(
            blocks=blocks,
            formula_index=formula_index,
            window_before=4,
        )

        for index in target_indexes:
            block = blocks[index]
            self.replace_formula_ref_in_text_block(
                block=block,
                old_number=old_number,
                new_number=new_number,
            )
    
    def is_text_reference_block(self, block: DocumentBlock) -> bool:
        return block.type in {
            "paragraph",
            "list_item",
            "figure_caption",
            "table_caption",
        }
    
    def is_section_boundary(self, block: DocumentBlock) -> bool:
        return block.type == "heading"
    
    def replace_formula_ref_in_text_block(
        self,
        block: DocumentBlock,
        old_number: int,
        new_number: int,
    ):
        old = f"({old_number})"
        new = f"({new_number})"

        if block.text:
            block.text = block.text.replace(old, new)

        #print("CHECK REF BLOCK:", block.type, repr(block.text))

        if block.inlines:
            for inline in block.inlines:
                if inline.type == "text" and inline.text:
                    inline.text = inline.text.replace(old, new)

    def replace_text_in_block(
        self,
        block: DocumentBlock,
        old: str,
        new: str,
    ):
        if block.text:
            block.text = block.text.replace(old, new)

        if block.inlines:
            for inline in block.inlines:
                if inline.type == "text" and inline.text:
                    inline.text = inline.text.replace(old, new)

    def get_text_blocks_before_formula(
        self,
        blocks: list[DocumentBlock],
        formula_index: int,
        window_before: int,
    ) -> list[int]:
        result = []
        count = 0
        i = formula_index - 1

        while i >= 0 and count < window_before:
            block = blocks[i]

            if self.is_section_boundary(block):
                break

            if self.is_text_reference_block(block):
                result.append(i)
                count += 1

            i -= 1

        return result
    
    def get_text_blocks_after_formula_in_allowed_sections(
        self,
        blocks: list[DocumentBlock],
        formula_index: int,
    ) -> list[int]:
        result = []
        inside_allowed_section = True

        i = formula_index + 1

        while i < len(blocks):
            block = blocks[i]

            if block.type == "heading":
                inside_allowed_section = self.is_allowed_formula_reference_section(block)
                i += 1
                continue

            if inside_allowed_section and self.is_text_reference_block(block):
                result.append(i)

            i += 1

        return result
    
    def block_contains_text(self, block: DocumentBlock, target: str) -> bool:
        if block.text and target in block.text:
            return True

        if block.inlines:
            for inline in block.inlines:
                if inline.type == "text" and inline.text and target in inline.text:
                    return True

        return False
    
    def is_allowed_formula_reference_section(self, block: DocumentBlock) -> bool:
        text = (block.text or "").strip().upper()

        excluded = {
            "СОДЕРЖАНИЕ",
            "СПИСОК ЛИТЕРАТУРЫ",
            "БИБЛИОГРАФИЧЕСКИЙ СПИСОК",
            "СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ",
            "ПРИЛОЖЕНИЕ",
            "ПРИЛОЖЕНИЯ",
        }

        return text not in excluded