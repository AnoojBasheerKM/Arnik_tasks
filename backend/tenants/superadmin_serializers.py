from rest_framework import serializers


class SuperAdminLoginSerializer(serializers.Serializer):
    username = serializers.CharField(trim_whitespace=True)
    password = serializers.CharField(write_only=True)

    def validate_username(self, value):
        if not value:
            raise serializers.ValidationError('Username is required.')
        return value

    def validate_password(self, value):
        if not value:
            raise serializers.ValidationError('Password is required.')
        return value
