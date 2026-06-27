from rest_framework import serializers


class RegisterSerializer(serializers.Serializer):
    company_name = serializers.CharField(max_length=255, trim_whitespace=True)
    email = serializers.EmailField(trim_whitespace=True)
    password = serializers.CharField(min_length=8, write_only=True)

    def validate_company_name(self, value):
        if not value:
            raise serializers.ValidationError('Company name is required.')
        return value

    def validate_email(self, value):
        if not value:
            raise serializers.ValidationError('Email is required.')
        return value.lower()


class LoginSerializer(serializers.Serializer):
    company_name = serializers.CharField(max_length=255, trim_whitespace=True)
    email = serializers.EmailField(trim_whitespace=True)
    password = serializers.CharField(write_only=True, allow_blank=False)

    def validate_company_name(self, value):
        if not value:
            raise serializers.ValidationError('Company name is required.')
        return value

    def validate_email(self, value):
        if not value:
            raise serializers.ValidationError('Email is required.')
        return value.lower()

    def validate_password(self, value):
        if not value:
            raise serializers.ValidationError('Password is required.')
        return value
