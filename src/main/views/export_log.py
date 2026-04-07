from rest_framework import filters, viewsets

from main.serializers import ExportLogSerializer
from models.export_log import ExportLog


class ExportLogView(viewsets.ModelViewSet):
    serializer_class = ExportLogSerializer
    http_method_names = ["get", "post", "head", "options"]
    filter_backends = [filters.SearchFilter]
    search_fields = ["name"]

    def get_queryset(self):
        return ExportLog.objects.all()
