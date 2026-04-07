from rest_framework import filters, mixins, viewsets

from main.serializers import ExportLogSerializer
from models.export_log import ExportLog


class ExportLogView(mixins.CreateModelMixin, mixins.ListModelMixin, viewsets.GenericViewSet):
    serializer_class = ExportLogSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ["data_name"]

    def get_queryset(self):
        return ExportLog.objects.all()
