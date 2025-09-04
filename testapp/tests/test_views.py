from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation
from decimal import Decimal
import json

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.client.force_authenticate(user=self.user)
        self.calculation_list_url = reverse('calculation-list-create')

    def test_get_endpoint(self):
        Calculation.objects.create(input1=Decimal('5.0000000000'), input2=Decimal('3.0000000000'), operation='+', user=self.user)
        response = self.client.get(self.calculation_list_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_post_endpoint_addition(self):
        data = {
            'input1': '5.0000000000',
            'input2': '3.0000000000',
            'operation': '+'
        }
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Calculation.objects.count(), 1)
        calculation = Calculation.objects.first()
        self.assertEqual(calculation.result, Decimal('8.0000000000'))

    def test_post_endpoint_subtraction(self):
        data = {
            'input1': '10.0000000000',
            'input2': '6.0000000000',
            'operation': '-'
        }
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        calculation = Calculation.objects.first()
        self.assertEqual(calculation.result, Decimal('4.0000000000'))

    def test_post_endpoint_multiplication(self):
        data = {
            'input1': '2.5000000000',
            'input2': '4.2000000000',
            'operation': '*'
        }
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        calculation = Calculation.objects.first()
        self.assertEqual(calculation.result, Decimal('10.5000000000'))

    def test_post_endpoint_division(self):
        data = {
            'input1': '10.0000000000',
            'input2': '2.0000000000',
            'operation': '/'
        }
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        calculation = Calculation.objects.first()
        self.assertEqual(calculation.result, Decimal('5.0000000000'))

    def test_post_endpoint_division_by_zero(self):
        data = {
            'input1': '10.0000000000',
            'input2': '0.0000000000',
            'operation': '/'
        }
        response = self.client.post(self.calculation_list_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        calculation = Calculation.objects.first()
        self.assertIsNone(calculation.result)
        self.assertEqual(calculation.error, "Division by zero is not allowed.")

    def test_unauthenticated_access(self):
         self.client.logout()
         response = self.client.get(self.calculation_list_url)
         self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_calculation_retrieve_update_destroy(self):
        calculation = Calculation.objects.create(input1=Decimal('5.0000000000'), input2=Decimal('3.0000000000'), operation='+', user=self.user)
        url = reverse('calculation-retrieve-update-destroy', kwargs={'pk': calculation.pk})

        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['input1'], '5.0000000000')

        update_data = {'input1': '6.0000000000', 'input2': '4.0000000000', 'operation': '+'}
        response = self.client.put(url, update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        calculation.refresh_from_db()
        self.assertEqual(calculation.input1, Decimal('6.0000000000'))
        self.assertEqual(calculation.result, Decimal('10.0000000000'))


        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_calculation_retrieve_update_destroy_different_user(self):
        other_user = User.objects.create_user(
            username='otheruser',
            email='other@example.com',
            password='testpass123'
        )
        calculation = Calculation.objects.create(input1=Decimal('5.0000000000'), input2=Decimal('3.0000000000'), operation='+', user=other_user)
        url = reverse('calculation-retrieve-update-destroy', kwargs={'pk': calculation.pk})
        
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        update_data = {'input1': '6.0000000000', 'input2': '4.0000000000', 'operation': '+'}
        response = self.client.put(url, update_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)