from django.db import models

from models.original_data import OriginalData


class DataField(models.Model):
    FIELD_TYPE_CHOICES = [
        ("int", "int"),
        ("str", "str"),
        ("bool", "bool"),
        ("float", "float"),
    ]

    original_data = models.ForeignKey(
        OriginalData,
        on_delete=models.CASCADE,
        related_name="data_fields",
    )
    name = models.CharField(max_length=255)
    field_type = models.CharField(max_length=10, choices=FIELD_TYPE_CHOICES)
    description = models.TextField(blank=True, default="")
    position = models.PositiveIntegerField(default=0)

    class Meta:
        app_label = "main"
        db_table = "data_fields"
        ordering = ["position", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["original_data", "name"],
                name="uniq_datafield_original_name",
            ),
        ]

    def __str__(self):
        return f"{self.name} ({self.field_type})"
