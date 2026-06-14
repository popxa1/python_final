from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model

User = get_user_model()


class UserAuthTests(APITestCase):

    def setUp(self):
        self.register_url = reverse('auth_register')
        self.login_url = reverse('token_obtain_pair')
        self.recovery_url = reverse('password_recovery')

        self.user_data = {
            "username": "testuser",
            "email": "testuser@gmail.com",
            "password": "StrongPassword123!",
            "password_confirm": "StrongPassword123!",
            "phone_number": "+995555123456",
            "recovery_question": "What is your pet's name?",
            "recovery_answer": "Buddy"
        }

    def test_successful_registration(self):
        # რეგისტრაცია გავლილია
        response = self.client.post(self.register_url, self.user_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 1)

        first_user = User.objects.first()
        self.assertEqual(getattr(first_user, 'email', None), "testuser@gmail.com")

    def test_registration_passwords_dont_match(self):
        # პაროლები არ ემთხვევა
        bad_data = self.user_data.copy()
        bad_data['password_confirm'] = "DifferentPassword123!"
        response = self.client.post(self.register_url, bad_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_registration_missing_recovery(self):
        # კითხვა არაა
        bad_data = self.user_data.copy()
        bad_data.pop('recovery_question')
        response = self.client.post(self.register_url, bad_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_successful_login(self):
        from users.serializers import RegisterSerializer
        serializer = RegisterSerializer(data=self.user_data)
        if serializer.is_valid():
            serializer.save()

        login_data = {
            "email": self.user_data['email'],
            "password": self.user_data['password']
        }
        response = self.client.post(self.login_url, login_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)

    def test_successful_password_recovery(self):
        # აღდგენა კითხვით
        from users.serializers import RegisterSerializer
        serializer = RegisterSerializer(data=self.user_data)
        if serializer.is_valid():
            serializer.save()

        recovery_data = {
            "email": self.user_data['email'],
            "recovery_question": self.user_data['recovery_question'],
            "recovery_answer": "buddy ",
            "new_password": "BrandNewPassword123!",
            "new_password_confirm": "BrandNewPassword123!"
        }
        response = self.client.post(self.recovery_url, recovery_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        user = User.objects.get(email=self.user_data['email'])
        self.assertTrue(user.check_password("BrandNewPassword123!"))