from django.db import models


class ExportLog(models.Model):
    DATA_TYPE_CHOICES = [
        ("original", "Original"),
        ("enhanced", "Enhanced"),
    ]

    data_type = models.CharField(max_length=20, choices=DATA_TYPE_CHOICES)
    data_name = models.CharField(max_length=255)
    exported_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        app_label = "main"
        db_table = "export_logs"
        ordering = ["-exported_at"]

    def __str__(self):
        return f"{self.data_type} - {self.data_name} ({self.exported_at})"
