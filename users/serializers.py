from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.hashers import make_password

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password_confirm = serializers.CharField(write_only=True, required=True)

    class Meta:
        model = User
        fields = [
            'username', 'email', 'phone_number',
            'password', 'password_confirm',
            'recovery_question', 'recovery_answer'
        ]
        extra_kwargs = {
            'password': {'write_only': True},
            'recovery_answer': {'write_only': True}
        }

    def validate_phone_number(self, value):
        if value == "" or value is None:
            return None
        return value

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({"password": "პაროლები არ ემთხვევა ერთმანეთს."})

        validate_password(attrs['password'])

        if not attrs.get('recovery_question') or not attrs.get('recovery_answer'):
            raise serializers.ValidationError({
                "recovery": "ექაუნთის აღდგენის კითხვა და პასუხი სავალდებულოა."
            })

        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')

        raw_password = validated_data.pop('password')
        hashed_password = make_password(raw_password)

        user = User.objects.create(
            username=validated_data['username'],
            email=validated_data['email'],
            password=hashed_password,
            phone_number=validated_data.get('phone_number'),
            recovery_question=validated_data.get('recovery_question'),
            recovery_answer=validated_data.get('recovery_answer')
        )
        return user


class PasswordRecoverySerializer(serializers.Serializer):
    email = serializers.EmailField(required=True)
    recovery_question = serializers.CharField(required=True)
    recovery_answer = serializers.CharField(required=True)
    new_password = serializers.CharField(write_only=True, required=True)
    new_password_confirm = serializers.CharField(write_only=True, required=True)

    def validate(self, attrs):
        if attrs['new_password'] != attrs['new_password_confirm']:
            raise serializers.ValidationError({"new_password": "ახალი პაროლები არ ემთხვევა ერთმანეთს."})

        try:
            user = User.objects.get(email=attrs['email'])
        except User.DoesNotExist:
            raise serializers.ValidationError({"email": "მომხმარებელი ამ იმეილით ვერ მოიძებნა."})

        user_question = getattr(user, 'recovery_question', None)
        user_answer = getattr(user, 'recovery_answer', None)

        if user_question != attrs['recovery_question'] or \
           (user_answer and user_answer.strip().lower() != attrs['recovery_answer'].strip().lower()):
            raise serializers.ValidationError({"recovery": "საიდუმლო კითხვა ან პასუხი არასწორია."})

        validate_password(attrs['new_password'])

        attrs['user'] = user
        return attrs

    def save(self):
        user = self.validated_data['user']
        user.set_password(self.validated_data['new_password'])
        user.save()
        return user