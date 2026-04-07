from django.db import transaction

from drf_spectacular.utils import OpenApiExample, extend_schema
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import status

from main.serializers import (
    EnhancedDataEnhanceRequestSerializer,
    EnhancedDataSerializer,
    sync_data_fields_for_original,
)
from main.tasks import process_enhancement_coordinator
from models.enhanced_data import EnhancedData
from models.enhanced_data_field import EnhancedDataField
from models.original_data import OriginalData


class EnhancedDataView(viewsets.ModelViewSet):
    serializer_class = EnhancedDataSerializer

    def get_queryset(self):
        return EnhancedData.objects.all().select_related("original_data").prefetch_related(
            "enhanced_data_fields"
        )

    def list(self, request, *args, **kwargs):
        try:
            return super().list(request, *args, **kwargs)
        except Exception as e:
            error_msg = str(e)
            if "status" in error_msg.lower() or "column" in error_msg.lower():
                return Response(
                    {
                        "error": "Database migration required. Please run: python manage.py makemigrations && python manage.py migrate"
                    },
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )
            import traceback

            traceback.print_exc()
            return Response({"error": error_msg}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @extend_schema(
        request=EnhancedDataEnhanceRequestSerializer,
        responses={202: EnhancedDataSerializer},
        description="Enhance the original data",
        examples=[
            OpenApiExample(
                name="Enhance the original data",
                value={
                    "original_data_id": 1,
                    "data_fields": [
                        {
                            "name": "name",
                            "field_type": "str",
                            "description": "Display name",
                            "position": 0,
                        },
                        {
                            "name": "age",
                            "field_type": "int",
                            "description": "Age in years",
                            "position": 1,
                        },
                    ],
                },
            )
        ],
    )
    @action(detail=False, methods=["post"], url_path="enhance")
    def enhance(self, request):
        req_serializer = EnhancedDataEnhanceRequestSerializer(data=request.data)
        if not req_serializer.is_valid():
            return Response(req_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        validated = req_serializer.validated_data
        original_data_id = validated["original_data_id"]
        fields_payload = validated["data_fields"]
        if not fields_payload:
            return Response(
                {"error": "data_fields must contain at least one field"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            original_data = OriginalData.objects.get(id=original_data_id)
        except OriginalData.DoesNotExist:
            return Response(
                {"error": f"OriginalData with id {original_data_id} not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        original_data_list = original_data.data
        if not original_data_list:
            return Response(
                {"error": "OriginalData contains no data"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not isinstance(original_data_list, list):
            return Response(
                {"error": "OriginalData.data must be an array"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            sync_data_fields_for_original(original_data, fields_payload)
            enhanced_data_obj = EnhancedData.objects.create(
                data=[],
                status="pending",
                original_data=original_data,
            )
            sorted_fields = sorted(
                fields_payload, key=lambda x: (x["position"], x["name"].strip().lower())
            )
            EnhancedDataField.objects.bulk_create(
                [
                    EnhancedDataField(
                        enhanced_data=enhanced_data_obj,
                        name=item["name"].strip(),
                        field_type=item["field_type"],
                        description=item.get("description") or "",
                        position=item["position"],
                    )
                    for item in sorted_fields
                ]
            )

        transaction.on_commit(
            lambda eid=enhanced_data_obj.id, rows=original_data_list: process_enhancement_coordinator.delay(
                eid, rows
            )
        )

        enhanced_data_obj = EnhancedData.objects.prefetch_related("enhanced_data_fields").get(
            pk=enhanced_data_obj.pk
        )
        return Response(
            EnhancedDataSerializer(enhanced_data_obj).data,
            status=status.HTTP_202_ACCEPTED,
        )
