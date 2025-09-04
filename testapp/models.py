from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal
from django.contrib.auth.models import User


class Calculation(models.Model):
    input1 = models.DecimalField(max_digits=20, decimal_places=10, validators=[MinValueValidator(Decimal('0'))])
    input2 = models.DecimalField(max_digits=20, decimal_places=10, validators=[MinValueValidator(Decimal('0'))])
    operation = models.CharField(max_length=1, choices=[('+', '+'), ('-', '-'), ('*', '*'), ('/', '/')])
    result = models.DecimalField(max_digits=20, decimal_places=10, null=True, blank=True)
    error = models.CharField(max_length=255, null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, related_name='calculations')

    def __str__(self):
        return f'{self.input1} {self.operation} {self.input2} = {self.result}'

    def perform_operation(self):
        try:
            if self.operation == '+':
                self.result = self.input1 + self.input2
            elif self.operation == '-':
                self.result = self.input1 - self.input2
            elif self.operation == '*':
                self.result = self.input1 * self.input2
            elif self.operation == '/':
                if self.input2 == 0:
                    raise ValueError("Division by zero is not allowed.")
                self.result = self.input1 / self.input2
            self.error = None
            self.result = self.result.quantize(Decimal('0.0000000000')) # Limit to 10 decimal places
        except ValueError as e:
            self.result = None
            self.error = str(e)
        except Exception as e:
            self.result = None
            self.error = "An unexpected error occurred."

    def clean(self):
        if self.operation not in ['+', '-', '*', '/']:
            raise ValueError("Invalid operation.")

    def save(self, *args, **kwargs):
        self.clean()  # Validate data before saving
        self.perform_operation()
        super().save(*args, **kwargs)