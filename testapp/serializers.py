from rest_framework import serializers
from .models import Calculation
from django.contrib.auth.models import User

class CalculationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calculation
        fields = ['id', 'input1', 'input2', 'operation', 'result', 'error', 'timestamp', 'user']
        read_only_fields = ['id', 'result', 'error', 'timestamp', 'user']

    def create(self, validated_data):
        user = self.context['request'].user
        calculation = Calculation.objects.create(user=user, **validated_data)
        return calculation

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'email')