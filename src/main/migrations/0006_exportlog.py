from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("main", "0005_datafield_enhanceddatafield_remove_originaldata_schema"),
    ]

    operations = [
        migrations.CreateModel(
            name="ExportLog",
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
                (
                    "data_type",
                    models.CharField(
                        choices=[("original", "Original"), ("enhanced", "Enhanced")],
                        max_length=20,
                    ),
                ),
                ("data_name", models.CharField(max_length=255)),
                ("exported_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={
                "db_table": "export_logs",
                "ordering": ["-exported_at"],
                "app_label": "main",
            },
        ),
    ]
