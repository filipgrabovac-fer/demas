from django.db import models

from models.enhanced_data import EnhancedData


class EnhancedDataField(models.Model):
    FIELD_TYPE_CHOICES = [
        ("int", "int"),
        ("str", "str"),
        ("bool", "bool"),
        ("float", "float"),
    ]

    enhanced_data = models.ForeignKey(
        EnhancedData,
        on_delete=models.CASCADE,
        related_name="enhanced_data_fields",
    )
    name = models.CharField(max_length=255)
    field_type = models.CharField(max_length=10, choices=FIELD_TYPE_CHOICES)
    description = models.TextField(blank=True, default="")
    position = models.PositiveIntegerField(default=0)

    class Meta:
        app_label = "main"
        db_table = "enhanced_data_fields"
        ordering = ["position", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["enhanced_data", "name"],
                name="uniq_enhanceddatafield_enhanced_name",
            ),
        ]

    def __str__(self):
        return f"{self.name} ({self.field_type})"
