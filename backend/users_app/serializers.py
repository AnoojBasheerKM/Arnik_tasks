from rest_framework import serializers

from users_app.models import CompanyUser


class CompanyUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CompanyUser
        fields = ('id', 'email', 'role', 'company_id')
        read_only_fields = ('id', 'company_id')


class CompanyUserCreateSerializer(serializers.Serializer):
    email = serializers.EmailField(trim_whitespace=True)
    password = serializers.CharField(min_length=8, write_only=True)

    def validate_email(self, value):
        if not value:
            raise serializers.ValidationError('Email is required.')
        return value.lower()

    def validate_password(self, value):
        if not value:
            raise serializers.ValidationError('Password is required.')
        return value
