from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from decimal import Decimal
from testapp.models import Calculation


class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_model_creation(self):
        calculation = Calculation.objects.create(
            input1=Decimal('5.0000000000'),
            input2=Decimal('3.0000000000'),
            operation='+',
            user=self.user
        )
        self.assertEqual(calculation.input1, Decimal('5.0000000000'))
        self.assertEqual(calculation.operation, '+')
        self.assertEqual(calculation.result, Decimal('8.0000000000'))
        self.assertEqual(calculation.error, None)
        self.assertEqual(calculation.user, self.user)

    def test_model_validation(self):
        with self.assertRaises(ValidationError):
            Calculation.objects.create(
                input1=Decimal('5.0000000000'),
                input2=Decimal('3.0000000000'),
                operation='!',  # Invalid operation
                user=self.user
            )

    def test_model_methods_addition(self):
        calculation = Calculation(input1=Decimal('5.0000000000'), input2=Decimal('3.0000000000'), operation='+')
        calculation.perform_operation()
        self.assertEqual(calculation.result, Decimal('8.0000000000'))
        self.assertIsNone(calculation.error)

    def test_model_methods_subtraction(self):
        calculation = Calculation(input1=Decimal('10.0000000000'), input2=Decimal('6.0000000000'), operation='-')
        calculation.perform_operation()
        self.assertEqual(calculation.result, Decimal('4.0000000000'))
        self.assertIsNone(calculation.error)

    def test_model_methods_multiplication(self):
        calculation = Calculation(input1=Decimal('2.5000000000'), input2=Decimal('4.2000000000'), operation='*')
        calculation.perform_operation()
        self.assertEqual(calculation.result, Decimal('10.5000000000'))
        self.assertIsNone(calculation.error)

    def test_model_methods_division(self):
        calculation = Calculation(input1=Decimal('10.0000000000'), input2=Decimal('2.0000000000'), operation='/')
        calculation.perform_operation()
        self.assertEqual(calculation.result, Decimal('5.0000000000'))
        self.assertIsNone(calculation.error)

    def test_model_methods_division_by_zero(self):
        calculation = Calculation(input1=Decimal('10.0000000000'), input2=Decimal('0.0000000000'), operation='/')
        calculation.perform_operation()
        self.assertIsNone(calculation.result)
        self.assertEqual(calculation.error, "Division by zero is not allowed.")

    def test_model_methods_invalid_operation(self):
        calculation = Calculation(input1=Decimal('1.0000000000'), input2=Decimal('2.0000000000'), operation='!')
        with self.assertRaises(ValueError) as context:
            calculation.clean()
        self.assertEqual(str(context.exception), "Invalid operation.")