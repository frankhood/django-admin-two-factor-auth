import base64
import os

import pyotp
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.test import TransactionTestCase
from freezegun import freeze_time

from admin_two_factor.models import TwoFactorVerification
from tests.factories import TwoFactorVerificationFactory


class TwoFactorVerificationModelTest(TransactionTestCase):
    # ======================================
    # python manage.py test tests.test_models.TwoFactorVerificationModelTest --settings=tests.settings
    # ======================================

    def test_user_field_targets_auth_user_model(self) -> None:
        # ======================================
        # python manage.py test tests.test_models.TwoFactorVerificationModelTest.test_user_field_targets_auth_user_model --settings=tests.settings
        # ======================================

        # Arrange
        user_field = TwoFactorVerification._meta.get_field("user")

        # Act
        related_model = user_field.related_model

        # Assert
        self.assertIs(related_model, get_user_model())

    @freeze_time("2026-12-02 10:00:15")
    def test_clean_activation_with_valid_code_stores_cached_secret(self) -> None:
        # ======================================
        # python manage.py test tests.test_models.TwoFactorVerificationModelTest.test_clean_activation_with_valid_code_stores_cached_secret --settings=tests.settings
        # ======================================

        # Arrange
        verification = TwoFactorVerificationFactory(secret=None, is_active=False)
        cached_secret = base64.b32encode(os.urandom(10)).decode()
        cache.set(f"user_secret_key_{verification.user.id}", cached_secret, 300)
        verification.is_active = True
        verification.code = pyotp.TOTP(cached_secret).now()

        # Act
        verification.clean()

        # Assert
        self.assertEqual(verification.secret, cached_secret)
        self.assertIsNone(verification.code)

    @freeze_time("2026-12-02 10:00:15")
    def test_clean_activation_with_wrong_code_raises(self) -> None:
        # ======================================
        # python manage.py test tests.test_models.TwoFactorVerificationModelTest.test_clean_activation_with_wrong_code_raises --settings=tests.settings
        # ======================================

        # Arrange
        verification = TwoFactorVerificationFactory(secret=None, is_active=False)
        cached_secret = base64.b32encode(os.urandom(10)).decode()
        cache.set(f"user_secret_key_{verification.user.id}", cached_secret, 300)
        verification.is_active = True
        verification.code = pyotp.TOTP(base64.b32encode(os.urandom(10)).decode()).now()

        # Act
        with self.assertRaisesMessage(ValidationError, "The code is wrong. please try again."):
            verification.clean()

        # Assert
        self.assertIsNone(verification.secret)

    def test_clean_activation_without_code_raises(self) -> None:
        # ======================================
        # python manage.py test tests.test_models.TwoFactorVerificationModelTest.test_clean_activation_without_code_raises --settings=tests.settings
        # ======================================

        # Arrange
        verification = TwoFactorVerificationFactory(secret=None, is_active=False)
        verification.is_active = True

        # Act
        with self.assertRaisesMessage(ValidationError, "The code field is required."):
            verification.clean()

        # Assert
        self.assertIsNone(verification.secret)

    @freeze_time("2026-12-02 10:00:15")
    def test_clean_deactivation_with_valid_code_clears_secret(self) -> None:
        # ======================================
        # python manage.py test tests.test_models.TwoFactorVerificationModelTest.test_clean_deactivation_with_valid_code_clears_secret --settings=tests.settings
        # ======================================

        # Arrange
        verification = TwoFactorVerificationFactory()
        verification.is_active = False
        verification.code = pyotp.TOTP(verification.secret).now()

        # Act
        verification.clean()

        # Assert
        self.assertIsNone(verification.secret)
        self.assertIsNone(verification.code)

    @freeze_time("2026-12-02 10:00:15")
    def test_clean_deactivation_with_wrong_code_raises(self) -> None:
        # ======================================
        # python manage.py test tests.test_models.TwoFactorVerificationModelTest.test_clean_deactivation_with_wrong_code_raises --settings=tests.settings
        # ======================================

        # Arrange
        verification = TwoFactorVerificationFactory()
        original_secret = verification.secret
        verification.is_active = False
        verification.code = pyotp.TOTP(base64.b32encode(os.urandom(10)).decode()).now()

        # Act
        with self.assertRaisesMessage(ValidationError, "The code is wrong. please try again."):
            verification.clean()

        # Assert
        self.assertEqual(verification.secret, original_secret)

    def test_get_qrcode_without_secret_returns_image_and_caches_secret(self) -> None:
        # ======================================
        # python manage.py test tests.test_models.TwoFactorVerificationModelTest.test_get_qrcode_without_secret_returns_image_and_caches_secret --settings=tests.settings
        # ======================================

        # Arrange
        verification = TwoFactorVerificationFactory(secret=None, is_active=False)

        # Act
        secret_key, encoded_image = verification.get_qrcode

        # Assert
        self.assertEqual(len(secret_key), 16)
        self.assertTrue(base64.b64decode(encoded_image))
        self.assertEqual(cache.get(f"user_secret_key_{verification.user.id}"), secret_key)

    def test_get_qrcode_with_secret_returns_no_image(self) -> None:
        # ======================================
        # python manage.py test tests.test_models.TwoFactorVerificationModelTest.test_get_qrcode_with_secret_returns_no_image --settings=tests.settings
        # ======================================

        # Arrange
        verification = TwoFactorVerificationFactory()

        # Act
        secret_key, encoded_image = verification.get_qrcode

        # Assert
        self.assertEqual(secret_key, verification.secret)
        self.assertIsNone(encoded_image)
