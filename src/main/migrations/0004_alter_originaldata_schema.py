from django.db import migrations, models


def upgrade_originaldata_schema_flat_to_nested(apps, schema_editor):
    OriginalData = apps.get_model("main", "OriginalData")
    valid_types = {"int", "str", "bool", "float"}
    for obj in OriginalData.objects.exclude(schema__isnull=True):
        raw = obj.schema
        if not raw or not isinstance(raw, dict):
            continue
        new_schema = {}
        changed = False
        for field_name, value in raw.items():
            if isinstance(value, str) and value in valid_types:
                new_schema[field_name] = {"type": value}
                changed = True
            else:
                new_schema[field_name] = value
        if changed:
            obj.schema = new_schema
            obj.save(update_fields=["schema"])


def downgrade_originaldata_schema_nested_to_flat(apps, schema_editor):
    OriginalData = apps.get_model("main", "OriginalData")
    for obj in OriginalData.objects.exclude(schema__isnull=True):
        raw = obj.schema
        if not raw or not isinstance(raw, dict):
            continue
        new_schema = {}
        changed = False
        for field_name, value in raw.items():
            if isinstance(value, dict) and "type" in value:
                new_schema[field_name] = value["type"]
                changed = True
            else:
                new_schema[field_name] = value
        if changed:
            obj.schema = new_schema
            obj.save(update_fields=["schema"])


class Migration(migrations.Migration):

    dependencies = [
        ("main", "0003_originaldata_schema"),
    ]

    operations = [
        migrations.RunPython(
            upgrade_originaldata_schema_flat_to_nested,
            downgrade_originaldata_schema_nested_to_flat,
        ),
        migrations.AlterField(
            model_name="originaldata",
            name="schema",
            field=models.JSONField(
                blank=True,
                default=dict,
                help_text="Schema definition mapping field names to field specs (e.g., {'id': {'type': 'int', 'description': 'User ID'}})",
                null=True,
            ),
        ),
    ]
