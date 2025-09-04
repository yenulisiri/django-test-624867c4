from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer, UserSerializer
from decimal import Decimal


class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_serializer_valid_data(self):
        data = {
            'input1': '5.0000000000',
            'input2': '3.0000000000',
            'operation': '+'
        }
        serializer = CalculationSerializer(data=data, context={'request': type('Request', (object,), {'user': self.user})})
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.input1, Decimal('5.0000000000'))
        self.assertEqual(calculation.operation, '+')
        self.assertEqual(calculation.result, Decimal('8.0000000000'))
        self.assertEqual(calculation.user, self.user)

    def test_serializer_invalid_data(self):
        data = {
            'input1': '5.0000000000',
            'input2': '3.0000000000',
            'operation': '!'  # Invalid operation
        }
        serializer = CalculationSerializer(data=data, context={'request': type('Request', (object,), {'user': self.user})})
        self.assertFalse(serializer.is_valid())
        self.assertIn('operation', serializer.errors)

    def test_user_serializer(self):
        user = User.objects.get(username='testuser')
        serializer = UserSerializer(user)
        expected_data = {
            'id': user.id,
            'username': 'testuser',
            'email': 'test@example.com'
        }
        self.assertEqual(serializer.data, expected_data)