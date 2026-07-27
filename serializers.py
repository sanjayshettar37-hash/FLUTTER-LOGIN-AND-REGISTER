from django.contrib.auth.models import User
from django.contrib.auth import authenticate
from rest_framework import serializers


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password']

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password'],
        )
        return user


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()  # can be a username OR an email
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        login_input = data['username'].strip()
        password = data['password']

        # If what was typed looks like an email, resolve it to the
        # matching username first (Django's User model authenticates
        # by username, not email).
        username = login_input
        if '@' in login_input:
            try:
                user_obj = User.objects.get(email__iexact=login_input)
                username = user_obj.username
            except User.DoesNotExist:
                raise serializers.ValidationError(
                    'Invalid username/email or password'
                )
            except User.MultipleObjectsReturned:
                raise serializers.ValidationError(
                    'Multiple accounts use this email. Log in with your username instead.'
                )

        user = authenticate(username=username, password=password)

        if not user:
            raise serializers.ValidationError(
                'Invalid username/email or password'
            )

        data['user'] = user
        return data


class ProfileSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']