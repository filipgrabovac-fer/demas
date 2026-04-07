from django.db import transaction
from rest_framework import serializers

from main.infer_data_fields import infer_fields_from_data_rows
from models.data_field import DataField
from models.enhanced_data import EnhancedData
from models.enhanced_data_field import EnhancedDataField
from models.export_log import ExportLog
from models.original_data import OriginalData


class DataFieldSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataField
        fields = ["id", "name", "field_type", "description", "position"]


class DataFieldWriteSerializer(serializers.Serializer):
    id = serializers.IntegerField(required=False, allow_null=True)
    name = serializers.CharField(max_length=255)
    field_type = serializers.ChoiceField(choices=["int", "str", "bool", "float"])
    description = serializers.CharField(required=False, allow_blank=True, default="")
    position = serializers.IntegerField(min_value=0)


class EnhancedDataFieldSerializer(serializers.ModelSerializer):
    class Meta:
        model = EnhancedDataField
        fields = ["id", "name", "field_type", "description", "position"]


def sync_data_fields_for_original(original_data, payload):
    if not isinstance(payload, list):
        raise serializers.ValidationError({"data_fields": "Must be a list."})

    write = DataFieldWriteSerializer(data=payload, many=True)
    write.is_valid(raise_exception=True)
    items = write.validated_data

    names_seen = set()
    for item in items:
        n = (item.get("name") or "").strip()
        if not n:
            raise serializers.ValidationError(
                {"data_fields": "Each field must have a non-empty name."}
            )
        if n.lower() in names_seen:
            raise serializers.ValidationError(
                {"data_fields": f"Duplicate field name: {n}"}
            )
        names_seen.add(n.lower())

    existing = {f.id: f for f in original_data.data_fields.all()}
    keep_ids = set()

    for item in items:
        fid = item.get("id")
        name = item["name"].strip()
        if fid and fid in existing:
            obj = existing[fid]
            obj.name = name
            obj.field_type = item["field_type"]
            obj.description = item.get("description") or ""
            obj.position = item["position"]
            obj.save()
            keep_ids.add(fid)
        else:
            DataField.objects.create(
                original_data=original_data,
                name=name,
                field_type=item["field_type"],
                description=item.get("description") or "",
                position=item["position"],
            )

    to_delete = set(existing.keys()) - keep_ids
    if to_delete:
        DataField.objects.filter(
            original_data=original_data, id__in=to_delete
        ).delete()


class OriginalDataSerializer(serializers.ModelSerializer):
    data_fields = DataFieldSerializer(many=True, read_only=True)

    class Meta:
        model = OriginalData
        fields = ["id", "data", "data_fields", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]

    def create(self, validated_data):
        with transaction.atomic():
            instance = OriginalData.objects.create(**validated_data)
            rows = instance.data if isinstance(instance.data, list) else []
            specs = infer_fields_from_data_rows(rows)
            if specs:
                DataField.objects.bulk_create(
                    [
                        DataField(
                            original_data=instance,
                            name=s["name"],
                            field_type=s["field_type"],
                            description=s.get("description") or "",
                            position=s["position"],
                        )
                        for s in specs
                    ]
                )
            return instance


class OriginalDataUpdateSerializer(serializers.ModelSerializer):
    data_fields = DataFieldWriteSerializer(many=True, required=False)

    class Meta:
        model = OriginalData
        fields = ["id", "data", "data_fields", "created_at", "updated_at"]
        read_only_fields = ["id", "created_at", "updated_at"]

    def to_representation(self, instance):
        return OriginalDataSerializer(instance, context=self.context).data

    def update(self, instance, validated_data):
        validated_data.pop("data_fields", None)
        data_fields_payload = self.initial_data.get("data_fields")

        with transaction.atomic():
            for attr, value in validated_data.items():
                setattr(instance, attr, value)
            instance.save()

            if data_fields_payload is not None:
                sync_data_fields_for_original(instance, data_fields_payload)

            return instance


class EnhancedDataSerializer(serializers.ModelSerializer):
    status = serializers.CharField(default="pending", required=False)
    enhanced_data_fields = EnhancedDataFieldSerializer(many=True, read_only=True)

    class Meta:
        model = EnhancedData
        fields = [
            "id",
            "data",
            "status",
            "created_at",
            "updated_at",
            "original_data",
            "enhanced_data_fields",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


class EnhancedDataEnhanceRequestSerializer(serializers.Serializer):
    original_data_id = serializers.IntegerField(
        help_text="ID of the OriginalData instance to enhance",
    )
    data_fields = DataFieldWriteSerializer(many=True)


class ExportLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExportLog
        fields = ["id", "data_type", "data_name", "exported_at"]
        read_only_fields = ["id", "exported_at"]
