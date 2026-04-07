from django.db import migrations, models
import django.db.models.deletion


def _infer_rows_from_data(rows, valid_types):
    if not rows or not isinstance(rows, list):
        return []
    column_types = {}
    key_order = []
    seen = set()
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
        ts = column_types.get(name, set())
        if not ts:
            ftype = "str"
        elif "int" in ts and "float" not in ts:
            ftype = "int"
        elif "float" in ts:
            ftype = "float"
        elif "bool" in ts:
            ftype = "bool"
        else:
            ftype = "str"
        out.append((name, ftype, "", position))
    return out


def migrate_schema_to_data_fields(apps, schema_editor):
    OriginalData = apps.get_model("main", "OriginalData")
    DataField = apps.get_model("main", "DataField")
    valid_types = {"int", "str", "bool", "float"}

    for od in OriginalData.objects.all():
        batch = []
        raw_schema = od.schema
        if raw_schema and isinstance(raw_schema, dict) and len(raw_schema) > 0:
            for pos, (name, spec) in enumerate(raw_schema.items()):
                if not name or not isinstance(name, str):
                    continue
                name = name.strip()
                if not name:
                    continue
                if isinstance(spec, str) and spec in valid_types:
                    ftype, desc = spec, ""
                elif isinstance(spec, dict) and spec.get("type") in valid_types:
                    ftype = spec["type"]
                    d = spec.get("description") or ""
                    desc = d if isinstance(d, str) else str(d)
                else:
                    ftype, desc = "str", ""
                batch.append(
                    DataField(
                        original_data_id=od.pk,
                        name=name,
                        field_type=ftype,
                        description=desc,
                        position=pos,
                    )
                )
        else:
            rows = od.data if isinstance(od.data, list) else []
            for name, ftype, desc, pos in _infer_rows_from_data(rows, valid_types):
                batch.append(
                    DataField(
                        original_data_id=od.pk,
                        name=name,
                        field_type=ftype,
                        description=desc,
                        position=pos,
                    )
                )
        if batch:
            DataField.objects.bulk_create(batch)


def reverse_migrate_data_fields_to_schema(apps, schema_editor):
    OriginalData = apps.get_model("main", "OriginalData")
    DataField = apps.get_model("main", "DataField")

    for od in OriginalData.objects.all():
        fields = DataField.objects.filter(original_data_id=od.pk).order_by(
            "position", "id"
        )
        schema = {}
        for f in fields:
            schema[f.name] = {
                "type": f.field_type,
                "description": f.description or "",
            }
        od.schema = schema
        od.save(update_fields=["schema"])
    DataField.objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ("main", "0004_alter_originaldata_schema"),
    ]

    operations = [
        migrations.CreateModel(
            name="DataField",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("name", models.CharField(max_length=255)),
                (
                    "field_type",
                    models.CharField(
                        choices=[
                            ("int", "int"),
                            ("str", "str"),
                            ("bool", "bool"),
                            ("float", "float"),
                        ],
                        max_length=10,
                    ),
                ),
                ("description", models.TextField(blank=True, default="")),
                ("position", models.PositiveIntegerField(default=0)),
                (
                    "original_data",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="data_fields",
                        to="main.originaldata",
                    ),
                ),
            ],
            options={
                "db_table": "data_fields",
                "ordering": ["position", "id"],
            },
        ),
        migrations.CreateModel(
            name="EnhancedDataField",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("name", models.CharField(max_length=255)),
                (
                    "field_type",
                    models.CharField(
                        choices=[
                            ("int", "int"),
                            ("str", "str"),
                            ("bool", "bool"),
                            ("float", "float"),
                        ],
                        max_length=10,
                    ),
                ),
                ("description", models.TextField(blank=True, default="")),
                ("position", models.PositiveIntegerField(default=0)),
                (
                    "enhanced_data",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="enhanced_data_fields",
                        to="main.enhanceddata",
                    ),
                ),
            ],
            options={
                "db_table": "enhanced_data_fields",
                "ordering": ["position", "id"],
            },
        ),
        migrations.AddConstraint(
            model_name="datafield",
            constraint=models.UniqueConstraint(
                fields=("original_data", "name"),
                name="uniq_datafield_original_name",
            ),
        ),
        migrations.AddConstraint(
            model_name="enhanceddatafield",
            constraint=models.UniqueConstraint(
                fields=("enhanced_data", "name"),
                name="uniq_enhanceddatafield_enhanced_name",
            ),
        ),
        migrations.RunPython(
            migrate_schema_to_data_fields,
            reverse_migrate_data_fields_to_schema,
        ),
        migrations.RemoveField(
            model_name="originaldata",
            name="schema",
        ),
    ]
