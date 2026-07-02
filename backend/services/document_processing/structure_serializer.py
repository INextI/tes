from lxml import etree

def make_json_safe(value):
    if value is None:
        return None

    if isinstance(value, (str, int, float, bool)):
        return value

    if isinstance(value, list):
        return [make_json_safe(item) for item in value]

    if isinstance(value, tuple):
        return [make_json_safe(item) for item in value]

    if isinstance(value, dict):
        safe_dict = {}

        for key, item in value.items():
            safe_key = key if isinstance(key, str) else str(key)
            safe_value = make_json_safe(item)

            if safe_value is not None:
                safe_dict[safe_key] = safe_value

        return safe_dict
    
    if isinstance(value, etree._Element):
        return etree.tostring(
            value,
            encoding="unicode",
        )

    if hasattr(value, "model_dump"):
        return make_json_safe(value.model_dump())

    return str(value)


def block_to_json(block, index: int):
    return {
        "id": index,
        "type": block.type,
        "text": block.text,
        "level": block.level,
        "role": block.role,
        "metadata": make_json_safe(block.metadata or {}),
        "rows": make_json_safe(block.rows),
        "formula_number": block.formula_number,
    }


def parsed_to_json_structure(parsed):
    return {
        "title": parsed.title,
        "author": parsed.author,
        "blocks": [
            block_to_json(block, index)
            for index, block in enumerate(parsed.blocks)
        ],
    }