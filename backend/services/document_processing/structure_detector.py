import re
from models import DocumentBlock, ParsedDocument


class StructureDetector:
    STRUCTURAL_HEADINGS = {
        "введение",
        "заключение",
        "список литературы",
        "библиографический список",
        "список источников",
        "содержание",
    }
    def parse(self, text: str) -> ParsedDocument:
        lines = [line.strip() for line in text.splitlines()]
        raw_blocks = [
            DocumentBlock(type="paragraph", text=line)
            for line in lines
            if line
        ]

        return self.parse_blocks(raw_blocks)

    def parse_blocks(self, raw_blocks: list[DocumentBlock]) -> ParsedDocument:
        blocks: list[DocumentBlock] = []

        title = None
        author = None

        list_context_active = False

        for index, raw_block in enumerate(raw_blocks):
            next_block = self.find_next_content_block(raw_blocks, index)
            if raw_block.type in {"table", "image", "formula"}:
                blocks.append(raw_block)
                list_context_active = False
                continue

            if raw_block.type == "list_item":
                blocks.append(raw_block)
                list_context_active = False
                continue

            line = (raw_block.text or "").strip()

            if not line:
                list_context_active = False
                continue

            if line.lower().startswith("тема:"):
                title = line.replace("Тема:", "").replace("тема:", "").strip()
                list_context_active = False
                continue

            if line.lower().startswith("автор:"):
                author = line.replace("Автор:", "").replace("автор:", "").strip()
                list_context_active = False
                continue

            if list_context_active:
                if self.is_context_list_item(line):
                    detected = DocumentBlock(
                        type="list_item",
                        text=self.clean_context_list_item(line),
                        metadata={
                            "list_type": "bullet",
                            "detected_from_context": True,
                        },
                    )

                    detected.metadata.update(raw_block.metadata)

                    # ВАЖНО: не переносим inlines, иначе текст может продублироваться
                    detected.inlines = []
                    detected.source_xml_element = None

                    blocks.append(detected)

                    if line.endswith("."):
                        list_context_active = False

                    continue

                list_context_active = False

            detected = self.detect_block(line)

            detected.metadata.update(raw_block.metadata)
            detected.inlines = raw_block.inlines
            detected.source_xml_element = raw_block.source_xml_element

            blocks.append(detected)

            if (
                detected.type == "paragraph"
                and self.should_open_context_list(line, next_block)
            ):
                list_context_active = True
            else:
                list_context_active = False

        return ParsedDocument(
            title=title,
            author=author,
            blocks=blocks,
        )
    
    def detect_heading_role(self, line: str, level: int | None) -> str | None:
        normalized = line.lower().strip()

        if normalized in self.STRUCTURAL_HEADINGS:
            return "structural"

        if normalized.startswith("приложение"):
            return "appendix"

        if level == 1:
            return "chapter"

        if level == 2:
            return "section"

        if level == 3:
            return "subsection"

        return None

    def detect_block(self, line: str) -> DocumentBlock:
        lower = line.lower().strip()


        if lower in {"[page_break]", "[разрыв страницы]"}:
            return DocumentBlock(
                type="page_break",
                text=""
            )

        if self.is_special_section(lower):
            return self.make_heading(line.upper(), 1)

        if self.is_subsubsection(line):
            return self.make_heading(line, 3)

        if self.is_subsection(line):
            return self.make_heading(line, 2)

        if self.is_chapter(line):
            return self.make_heading(line, 1)

        if self.is_figure_caption(line):
            return DocumentBlock(type="figure_caption", text=line)

        if self.is_table_caption(line):
            return DocumentBlock(type="table_caption", text=line)

        if self.is_reference_item(line):
            return DocumentBlock(type="reference", text=line)
        
        if self.is_formula_explanation(line):
            return DocumentBlock(
                type="paragraph",
                text=line,
                metadata={
                    "formula_explanation": True,
                },
            )

        if self.is_list_item(line):
            return DocumentBlock(
                type="list_item",
                text=self.clean_list_marker(line),
                inlines=[],
                source_xml_element=None,
                metadata={
                    "list_type": self.detect_list_type(line),
                    "detected_from_text": True,
                },
            )

        return DocumentBlock(type="paragraph", text=line)
    
    def make_heading(self, text: str, level: int) -> DocumentBlock:
        role = self.detect_heading_role(text, level)

        return DocumentBlock(
            type="heading",
            text=text,
            level=level,
            role=role,
            metadata={
                "role": role,
            },
        )

    def is_special_section(self, line: str) -> bool:
        return line in self.STRUCTURAL_HEADINGS or line.startswith("приложение")

    def is_chapter(self, line: str) -> bool:
        return bool(re.match(r"^(глава\s+)?\d+\s+.+", line.lower()))

    def is_subsection(self, line: str) -> bool:
        return bool(re.match(r"^\d+\.\d+\s+.+", line))

    def is_subsubsection(self, line: str) -> bool:
        return bool(re.match(r"^\d+\.\d+\.\d+\s+.+", line))

    def is_list_item(self, line: str) -> bool:
        stripped = line.strip()

        return bool(
            re.match(r"^[-–—•]\s+.+", stripped)
            or re.match(r"^\d+[\.\)]\s+.+", stripped)
            or re.match(r"^[а-яА-Яa-zA-Z][\.\)]\s+.+", stripped)
        )

    def is_figure_caption(self, line: str) -> bool:
        return bool(re.match(r"^рисунок\s+\d+", line.lower()))

    def is_table_caption(self, line: str) -> bool:
        return bool(re.match(r"^таблица\s+\d+", line.lower()))

    def is_reference_item(self, line: str) -> bool:
        return bool(re.match(r"^\[\d+\]|^\d+\.\s+.+", line))
    
    def detect_list_type(self, line: str) -> str:
        stripped = line.strip()

        if re.match(r"^\d+[\.\)]\s+.+", stripped):
            return "number"

        if re.match(r"^[а-яА-Яa-zA-Z][\.\)]\s+.+", stripped):
            return "letter"

        return "bullet"
    
    def clean_list_marker(self, line: str) -> str:
        stripped = line.strip()

        patterns = [
            r"^[-–—•]\s+",
            r"^\d+[\.\)]\s+",
            r"^[а-яА-Яa-zA-Z][\.\)]\s+",
        ]

        for pattern in patterns:
            stripped = re.sub(pattern, "", stripped)

        return stripped
    
    def opens_context_list(self, line: str) -> bool:
        return line.strip().endswith(":")


    def is_context_list_item(self, line: str) -> bool:
        stripped = line.strip()

        if len(stripped) < 3:
            return False

        return stripped.endswith(";") or stripped.endswith(".")


    def clean_context_list_item(self, line: str) -> str:
        return line.strip()
    
    def find_next_content_block(
        self,
        blocks: list[DocumentBlock],
        index: int,
    ) -> DocumentBlock | None:
        for block in blocks[index + 1:]:
            if block.type == "page_break":
                continue

            text = (block.text or "").strip()

            if block.type == "paragraph" and not text:
                continue

            return block

        return None


    def is_formula_explanation(self, line: str) -> bool:
        stripped = line.strip().lower()

        return bool(
            re.match(r"^где\b", stripped)
            or re.match(r"^где\s+.+[—-]\s+.+", stripped)
        )


    def should_open_context_list(
        self,
        current_line: str,
        next_block: DocumentBlock | None,
    ) -> bool:
        if not self.opens_context_list(current_line):
            return False

        if next_block is None:
            return False

        if next_block.type in {"formula", "table", "image"}:
            return False

        if next_block.type not in {"paragraph", "list_item"}:
            return False

        next_text = next_block.text or ""

        if self.is_formula_explanation(next_text):
            return False

        return self.is_context_list_item(next_text)