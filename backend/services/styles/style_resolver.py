from services.styles.style_config import VKRStyleConfig, TextStyle


class StyleResolver:
    def __init__(self, config: VKRStyleConfig):
        self.config = config

    def for_heading(self, role: str | None, level: int | None) -> TextStyle:
        if role == "structural":
            return self.config.headings.structural

        if role == "appendix":
            return self.config.headings.appendix

        if role == "chapter":
            return self.config.headings.chapter

        if role == "section":
            return self.config.headings.section

        if role == "subsection":
            return self.config.headings.subsection

        if level == 1:
            return self.config.headings.chapter

        if level == 2:
            return self.config.headings.section

        if level == 3:
            return self.config.headings.subsection

        return self.config.headings.chapter

    def for_block(
        self,
        block_type: str,
        level: int | None = None,
        role: str | None = None,
    ) -> TextStyle:
        if block_type == "heading":
            return self.for_heading(role, level)

        if block_type == "list_item":
            return self.config.list_item

        if block_type == "reference":
            return self.config.bibliography

        if block_type == "figure_caption":
            return self.config.figure_caption

        if block_type == "table_caption":
            return self.config.table_caption

        if block_type == "formula":
            return self.config.formula

        return self.config.normal