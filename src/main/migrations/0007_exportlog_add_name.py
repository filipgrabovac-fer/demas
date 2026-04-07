from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("main", "0006_exportlog"),
    ]

    operations = [
        migrations.AddField(
            model_name="exportlog",
            name="name",
            field=models.CharField(default="", max_length=255),
            preserve_default=False,
        ),
    ]
