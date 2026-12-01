from rest_framework import serializers

from .models import FileShare, FileVersion, SharedFile


class SharedFileSerializer(serializers.ModelSerializer):
    owner = serializers.CharField(source="owner.username", read_only=True)
    shared_with_me = serializers.SerializerMethodField()
    is_owner = serializers.SerializerMethodField()
    version_count = serializers.SerializerMethodField()
    key_envelopes = serializers.SerializerMethodField()

    class Meta:
        model = SharedFile
        fields = (
            "id", "owner", "original_name", "content_type", "size",
            "description", "created_at", "shared_with_me", "is_owner", "classification",
            "current_version", "version_count", "scan_status", "is_encrypted",
            "key_envelopes",
        )
        read_only_fields = fields

    def get_shared_with_me(self, obj):
        return getattr(obj, "_shared_with_me", False)

    def get_is_owner(self, obj):
        request = self.context.get("request")
        return bool(request and request.user.is_authenticated and obj.owner_id == request.user.id)

    def get_version_count(self, obj):
        return obj.versions.count()

    def get_key_envelopes(self, obj):
        request = self.context.get("request")
        if not obj.is_encrypted or not request or not request.user.is_authenticated:
            return {}
        return obj.key_envelopes.get(str(request.user.id), {})


class FileVersionSerializer(serializers.ModelSerializer):
    uploaded_by = serializers.CharField(source="uploaded_by.username", read_only=True)
    is_current = serializers.SerializerMethodField()
    key_envelopes = serializers.SerializerMethodField()

    class Meta:
        model = FileVersion
        fields = (
            "version", "size", "note", "uploaded_by", "created_at", "is_current",
            "is_encrypted", "key_envelopes",
        )
        read_only_fields = fields

    def get_is_current(self, obj):
        return obj.version == obj.file.current_version

    def get_key_envelopes(self, obj):
        request = self.context.get("request")
        if not obj.is_encrypted or not request or not request.user.is_authenticated:
            return {}
        return obj.key_envelopes.get(str(request.user.id), {})


class FileShareSerializer(serializers.ModelSerializer):
    file_name = serializers.CharField(source="file.original_name", read_only=True)
    shared_with = serializers.CharField(source="shared_with.username", read_only=True, default=None)
    is_expired = serializers.BooleanField(read_only=True)

    class Meta:
        model = FileShare
        fields = (
            "id", "file", "file_name", "shared_with", "token", "access",
            "expires_at", "created_at", "accessed_count", "last_accessed_at", "is_expired",
        )
        read_only_fields = fields
