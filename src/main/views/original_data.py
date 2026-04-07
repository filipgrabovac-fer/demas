from rest_framework import viewsets

from main.serializers import OriginalDataSerializer, OriginalDataUpdateSerializer
from models.original_data import OriginalData


class OriginalDataView(viewsets.ModelViewSet):
    serializer_class = OriginalDataSerializer

    def get_serializer_class(self):
        if self.action in ("update", "partial_update"):
            return OriginalDataUpdateSerializer
        return OriginalDataSerializer

    def get_queryset(self):
        return OriginalData.objects.all().prefetch_related("data_fields")
