from django.contrib.auth.models import AbstractUser
from django.db import models
from django.core.validators import RegexValidator


class User(AbstractUser):
    # მობილურის ნომრის ვალიდატორი
    phone_regex = RegexValidator(
        regex=r'^\+?1?\d{9,15}$',
        message="ტელეფონის ნომერი უნდა იყოს ფორმატში: '+995XXXXXXXXX'."
    )
    phone_number = models.CharField(validators=[phone_regex], max_length=17, unique=True, blank=True, null=True)

    is_email_verified = models.BooleanField(default=False)
    is_phone_verified = models.BooleanField(default=False)

    # ექაუნთის აღდგენის კითხვა და პასუხი
    recovery_question = models.CharField(max_length=255, blank=True, null=True)
    recovery_answer = models.CharField(max_length=255, blank=True, null=True)

    email = models.EmailField(unique=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return self.email