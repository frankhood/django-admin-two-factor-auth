import base64
import os

import pyotp
from django.contrib.staticfiles import finders
from django.core.cache import cache
from django.test import TransactionTestCase
from django.urls import reverse
from freezegun import freeze_time

from admin_two_factor.models import TwoFactorVerification
from tests.factories import TwoFactorVerificationFactory, UserFactory


class AdminLoginTemplateTest(TransactionTestCase):
    # ======================================
    # python manage.py test tests.test_admin.AdminLoginTemplateTest --settings=tests.settings
    # ======================================

    def test_login_page_loads_verification_assets(self) -> None:
        # ======================================
        # python manage.py test tests.test_admin.AdminLoginTemplateTest.test_login_page_loads_verification_assets --settings=tests.settings
        # ======================================

        # Arrange
        login_url = reverse("admin:login")

        # Act
        response = self.client.get(login_url)

        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="login-form"')
        self.assertContains(response, 'name="csrfmiddlewaretoken"')
        self.assertContains(response, f'id="CheckTwoStep" data-url="{reverse("two_factor:verification")}"')
        self.assertContains(response, "two_step_assets/js/verification.js")
        self.assertContains(response, "two_step_assets/jquery-cookie/jquery.cookie.js")
        self.assertContains(response, "two_step_assets/css/jquery-confirm.min.css")


class TwoStepVerificationAdminTest(TransactionTestCase):
    # ======================================
    # python manage.py test tests.test_admin.TwoStepVerificationAdminTest --settings=tests.settings
    # ======================================

    def test_changelist_lists_verifications(self) -> None:
        # ======================================
        # python manage.py test tests.test_admin.TwoStepVerificationAdminTest.test_changelist_lists_verifications --settings=tests.settings
        # ======================================

        # Arrange
        superuser = UserFactory(is_superuser=True)
        verification = TwoFactorVerificationFactory()
        self.client.force_login(superuser)

        # Act
        response = self.client.get(reverse("admin:admin_two_factor_twofactorverification_changelist"))

        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, verification.user.username)

    def test_add_redirects_to_change_view(self) -> None:
        # ======================================
        # python manage.py test tests.test_admin.TwoStepVerificationAdminTest.test_add_redirects_to_change_view --settings=tests.settings
        # ======================================

        # Arrange
        superuser = UserFactory(is_superuser=True)
        enrolled_user = UserFactory()
        self.client.force_login(superuser)

        # Act
        response = self.client.post(
            reverse("admin:admin_two_factor_twofactorverification_add"), data={"user": enrolled_user.id}
        )

        # Assert
        created_verification = TwoFactorVerification.objects.get(user=enrolled_user)
        self.assertRedirects(
            response,
            reverse("admin:admin_two_factor_twofactorverification_change", args=[created_verification.id]),
        )

    def test_change_view_without_secret_shows_qrcode(self) -> None:
        # ======================================
        # python manage.py test tests.test_admin.TwoStepVerificationAdminTest.test_change_view_without_secret_shows_qrcode --settings=tests.settings
        # ======================================

        # Arrange
        superuser = UserFactory(is_superuser=True)
        verification = TwoFactorVerificationFactory(secret=None, is_active=False)
        self.client.force_login(superuser)

        # Act
        response = self.client.get(
            reverse("admin:admin_two_factor_twofactorverification_change", args=[verification.id])
        )

        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Two Step QR Code")
        self.assertContains(response, 'src="data:image/png;base64,')

    def test_change_view_with_secret_hides_qrcode(self) -> None:
        # ======================================
        # python manage.py test tests.test_admin.TwoStepVerificationAdminTest.test_change_view_with_secret_hides_qrcode --settings=tests.settings
        # ======================================

        # Arrange
        superuser = UserFactory(is_superuser=True)
        verification = TwoFactorVerificationFactory()
        self.client.force_login(superuser)

        # Act
        response = self.client.get(
            reverse("admin:admin_two_factor_twofactorverification_change", args=[verification.id])
        )

        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, 'src="data:image/png;base64,')

    @freeze_time("2026-12-02 10:00:15")
    def test_change_form_activation_with_valid_code_stores_secret(self) -> None:
        # ======================================
        # python manage.py test tests.test_admin.TwoStepVerificationAdminTest.test_change_form_activation_with_valid_code_stores_secret --settings=tests.settings
        # ======================================

        # Arrange
        superuser = UserFactory(is_superuser=True)
        verification = TwoFactorVerificationFactory(secret=None, is_active=False)
        self.client.force_login(superuser)
        change_url = reverse("admin:admin_two_factor_twofactorverification_change", args=[verification.id])
        self.client.get(change_url)
        cached_secret = cache.get(f"user_secret_key_{verification.user.id}")

        # Act
        response = self.client.post(
            change_url,
            data={
                "user": verification.user.id,
                "code": pyotp.TOTP(cached_secret).now(),
                "is_active": "on",
                "_save": "Save",
            },
        )

        # Assert
        self.assertRedirects(response, reverse("admin:admin_two_factor_twofactorverification_changelist"))
        verification.refresh_from_db()
        self.assertTrue(verification.is_active)
        self.assertEqual(verification.secret, cached_secret)
        self.assertIsNone(verification.code)
        self.assertIn(f"two_step_{superuser.id}", self.client.session)

    @freeze_time("2026-12-02 10:00:15")
    def test_change_form_activation_with_wrong_code_shows_error(self) -> None:
        # ======================================
        # python manage.py test tests.test_admin.TwoStepVerificationAdminTest.test_change_form_activation_with_wrong_code_shows_error --settings=tests.settings
        # ======================================

        # Arrange
        superuser = UserFactory(is_superuser=True)
        verification = TwoFactorVerificationFactory(secret=None, is_active=False)
        self.client.force_login(superuser)
        change_url = reverse("admin:admin_two_factor_twofactorverification_change", args=[verification.id])
        self.client.get(change_url)
        unrelated_secret = base64.b32encode(os.urandom(10)).decode()

        # Act
        response = self.client.post(
            change_url,
            data={
                "user": verification.user.id,
                "code": pyotp.TOTP(unrelated_secret).now(),
                "is_active": "on",
                "_save": "Save",
            },
        )

        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "The code is wrong. please try again.")
        verification.refresh_from_db()
        self.assertFalse(verification.is_active)
        self.assertIsNone(verification.secret)

    @freeze_time("2026-12-02 10:00:15")
    def test_change_form_deactivation_with_valid_code_clears_secret(self) -> None:
        # ======================================
        # python manage.py test tests.test_admin.TwoStepVerificationAdminTest.test_change_form_deactivation_with_valid_code_clears_secret --settings=tests.settings
        # ======================================

        # Arrange
        superuser = UserFactory(is_superuser=True)
        verification = TwoFactorVerificationFactory()
        self.client.force_login(superuser)

        # Act
        response = self.client.post(
            reverse("admin:admin_two_factor_twofactorverification_change", args=[verification.id]),
            data={
                "user": verification.user.id,
                "code": pyotp.TOTP(verification.secret).now(),
                "_save": "Save",
            },
        )

        # Assert
        self.assertRedirects(response, reverse("admin:admin_two_factor_twofactorverification_changelist"))
        verification.refresh_from_db()
        self.assertFalse(verification.is_active)
        self.assertIsNone(verification.secret)


class StaticAssetsTest(TransactionTestCase):
    # ======================================
    # python manage.py test tests.test_admin.StaticAssetsTest --settings=tests.settings
    # ======================================

    def test_verification_assets_are_shipped_with_the_app(self) -> None:
        # ======================================
        # python manage.py test tests.test_admin.StaticAssetsTest.test_verification_assets_are_shipped_with_the_app --settings=tests.settings
        # ======================================

        # Arrange
        asset_paths = [
            "two_step_assets/js/verification.js",
            "two_step_assets/js/jquery-3.5.1.min.js",
            "two_step_assets/js/jquery-confirm.min.js",
            "two_step_assets/css/jquery-confirm.min.css",
            "two_step_assets/jquery-cookie/jquery.cookie.js",
        ]

        # Act
        found_paths = {asset_path: finders.find(asset_path) for asset_path in asset_paths}

        # Assert
        for asset_path, found_path in found_paths.items():
            with self.subTest(asset_path):
                self.assertIsNotNone(found_path)
