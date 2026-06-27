from rest_framework import serializers

from tenants.models import Company


class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = ('id', 'name', 'db_name', 'created_at')


class AdminCompanyCreateSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=255, trim_whitespace=True)
    owner_email = serializers.EmailField(required=False)
    owner_password = serializers.CharField(min_length=8, required=False, write_only=True)

    def validate(self, data):
        has_email = bool(data.get('owner_email'))
        has_password = bool(data.get('owner_password'))
        if has_email != has_password:
            raise serializers.ValidationError(
                'Provide both owner_email and owner_password, or leave both empty.',
            )
        return data
