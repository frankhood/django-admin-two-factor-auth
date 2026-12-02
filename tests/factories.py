import base64
import os

import factory
from django.contrib.auth import get_user_model

from admin_two_factor.models import TwoFactorVerification


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = get_user_model()
        skip_postgeneration_save = True

    username = factory.Sequence(lambda number: f"user{number}")
    email = factory.LazyAttribute(lambda user: f"{user.username}@example.com")
    password = factory.django.Password("password")
    is_staff = True


class TwoFactorVerificationFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = TwoFactorVerification

    user = factory.SubFactory(UserFactory)
    secret = factory.LazyFunction(lambda: base64.b32encode(os.urandom(10)).decode())
    is_active = True
