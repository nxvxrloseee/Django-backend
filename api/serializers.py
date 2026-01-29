from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from .models import *


class UserSerializer(serializers.ModelSerializer):
    """User serializer"""

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'role', 'trainer', 'first_name', 'last_name']
        read_only_fields = ['id']


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Custom JWT token serializer with additional claims"""

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        # Add custom claims
        token['username'] = user.username
        token['role'] = user.role
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        # Add extra responses
        data['user'] = {
            'id': self.user.id,
            'username': self.user.username,
            'email': self.user.email,
            'role': self.user.role,
        }
        return data


class TrainerSerializer(serializers.ModelSerializer):
    """Trainer serializer"""

    class Meta:
        model = Trainer
        fields = '__all__'


class ClientSerializer(serializers.ModelSerializer):
    """Client serializer"""

    class Meta:
        model = Client
        fields = '__all__'


class MembershipTypeSerializer(serializers.ModelSerializer):
    """Membership type serializer"""

    class Meta:
        model = MembershipType
        fields = '__all__'


class MembershipSerializer(serializers.ModelSerializer):
    """Membership serializer"""
    client_name = serializers.CharField(source='client.surname', read_only=True)
    type_name = serializers.CharField(source='type.name', read_only=True)

    class Meta:
        model = Membership
        fields = '__all__'


class HallSerializer(serializers.ModelSerializer):
    """Hall serializer"""

    class Meta:
        model = Hall
        fields = '__all__'


class TrainingSerializer(serializers.ModelSerializer):
    """Training serializer"""
    trainer_name = serializers.CharField(source='trainer.surname', read_only=True)
    hall_name = serializers.CharField(source='hall.name', read_only=True)
    type_name = serializers.CharField(source='training_type.name', read_only=True)

    class Meta:
        model = Training
        fields = '__all__'


class AttendanceSerializer(serializers.ModelSerializer):
    """Attendance serializer"""
    client_details = ClientSerializer(source='client', read_only=True)

    class Meta:
        model = Attendance
        fields = '__all__'


class PaymentSerializer(serializers.ModelSerializer):
    """Payment serializer"""
    client_name = serializers.CharField(source='client.surname', read_only=True)

    class Meta:
        model = Payment
        fields = '__all__'

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Сумма платежа должна быть положительной")
        return value