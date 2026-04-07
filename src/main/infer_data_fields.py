VALID_TYPES = frozenset({"int", "str", "bool", "float"})


def _parse_schema_entry(spec, valid_types=VALID_TYPES):
    if isinstance(spec, str) and spec in valid_types:
        return spec, ""
    if isinstance(spec, dict) and spec.get("type") in valid_types:
        desc = spec.get("description") or ""
        if not isinstance(desc, str):
            desc = str(desc)
        return spec["type"], desc
    return "str", ""


def infer_fields_from_schema(schema: dict | None) -> list[dict]:
    if not schema or not isinstance(schema, dict):
        return []
    out = []
    for position, (name, spec) in enumerate(schema.items()):
        if not name or not isinstance(name, str):
            continue
        ftype, desc = _parse_schema_entry(spec)
        out.append(
            {
                "name": name.strip(),
                "field_type": ftype,
                "description": desc,
                "position": position,
            }
        )
    return out


def _collect_column_types(rows: list) -> dict[str, set[str]]:
    column_types: dict[str, set[str]] = {}
    for row in rows:
        if not isinstance(row, dict):
            continue
        for key, value in row.items():
            if key not in column_types:
                column_types[key] = set()
            if value is None:
                continue
            if isinstance(value, bool):
                column_types[key].add("bool")
            elif isinstance(value, int):
                column_types[key].add("int")
            elif isinstance(value, float):
                column_types[key].add("float")
            elif isinstance(value, str):
                column_types[key].add("str")
    return column_types


def _resolve_type(types_set: set[str]) -> str:
    if "int" in types_set and "float" not in types_set:
        return "int"
    if "float" in types_set:
        return "float"
    if "bool" in types_set:
        return "bool"
    return "str"


def infer_fields_from_data_rows(rows: list | None) -> list[dict]:
    if not rows or not isinstance(rows, list) or len(rows) == 0:
        return []

    column_types = _collect_column_types(rows)
    key_order: list[str] = []
    seen: set[str] = set()
    for row in rows:
        if isinstance(row, dict):
            for k in row.keys():
                if k not in seen:
                    seen.add(k)
                    key_order.append(k)

    for row in rows:
        if isinstance(row, dict):
            for k in row.keys():
                if k not in column_types:
                    column_types[k] = set()

    out = []
    for position, name in enumerate(key_order):
        types_set = column_types.get(name, set())
        if not types_set:
            ftype = "str"
        else:
            ftype = _resolve_type(types_set)
        out.append(
            {
                "name": name,
                "field_type": ftype,
                "description": "",
                "position": position,
            }
        )
    return out
