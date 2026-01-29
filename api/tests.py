from django.test import TestCase
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from .models import *

User = get_user_model()


class AuthenticationTestCase(TestCase):
    """Test authentication"""

    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            role='admin'
        )

    def test_login(self):
        """Test user login"""
        response = self.client.post('/api/auth/login/', {
            'username': 'testuser',
            'password': 'testpass123'
        })
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        response = self.client.post('/api/auth/login/', {
            'username': 'testuser',
            'password': 'wrongpassword'
        })
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class ClientTestCase(TestCase):
    """Test client operations"""

    def setUp(self):
        self.client_api = APIClient()
        self.user = User.objects.create_user(
            username='admin',
            password='admin123',
            role='admin'
        )
        self.client_api.force_authenticate(user=self.user)

    def test_create_client(self):
        """Test creating a client"""
        data = {
            'name': 'Иван',
            'surname': 'Иванов',
            'phone': '+79991234567',
            'email': 'ivan@example.com',
            'birth_date': '1990-01-01'
        }
        response = self.client_api.post('/api/clients/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_list_clients(self):
        """Test listing clients"""
        Client.objects.create(
            name='Петр',
            surname='Петров',
            phone='+79999999999',
            birth_date='1985-05-05'
        )
        response = self.client_api.get('/api/clients/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreater(len(response.data), 0)