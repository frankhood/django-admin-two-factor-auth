from urllib.parse import urlencode

import pyotp
from django.test import TransactionTestCase
from django.urls import reverse
from freezegun import freeze_time

from tests.factories import TwoFactorVerificationFactory, UserFactory


class AdminLoginFlowTest(TransactionTestCase):
    # ======================================
    # python manage.py test tests.test_login_flow.AdminLoginFlowTest --settings=tests.settings
    # ======================================

    @freeze_time("2026-12-02 10:00:15")
    def test_verified_code_then_login_keeps_admin_session(self) -> None:
        # ======================================
        # python manage.py test tests.test_login_flow.AdminLoginFlowTest.test_verified_code_then_login_keeps_admin_session --settings=tests.settings
        # ======================================

        # Arrange
        verification = TwoFactorVerificationFactory(user__password="correct-password", user__is_superuser=True)
        self.client.put(
            reverse("two_factor:verification"),
            data=urlencode(
                {
                    "username": verification.user.username,
                    "password": "correct-password",
                    "code": pyotp.TOTP(verification.secret).now(),
                }
            ),
            content_type="application/x-www-form-urlencoded",
        )

        # Act
        login_response = self.client.post(
            reverse("admin:login"),
            data={
                "username": verification.user.username,
                "password": "correct-password",
                "next": reverse("admin:index"),
            },
        )
        index_response = self.client.get(reverse("admin:index"))

        # Assert
        self.assertRedirects(login_response, reverse("admin:index"), fetch_redirect_response=False)
        self.assertEqual(index_response.status_code, 200)
        self.assertFalse(index_response.context["can_redirect"])
        self.assertEqual(self.client.session["_auth_user_id"], str(verification.user.id))
        self.assertIn(f"two_step_{verification.user.id}", self.client.session)

    def test_login_without_verified_code_is_logged_out_on_next_admin_page(self) -> None:
        # ======================================
        # python manage.py test tests.test_login_flow.AdminLoginFlowTest.test_login_without_verified_code_is_logged_out_on_next_admin_page --settings=tests.settings
        # ======================================

        # Arrange
        verification = TwoFactorVerificationFactory(user__password="correct-password", user__is_superuser=True)

        # Act
        login_response = self.client.post(
            reverse("admin:login"),
            data={
                "username": verification.user.username,
                "password": "correct-password",
                "next": reverse("admin:index"),
            },
        )
        index_response = self.client.get(reverse("admin:index"))

        # Assert
        self.assertRedirects(login_response, reverse("admin:index"), fetch_redirect_response=False)
        self.assertTrue(index_response.context["can_redirect"])
        self.assertContains(index_response, "location.reload();")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_of_staff_without_two_factor_keeps_admin_session(self) -> None:
        # ======================================
        # python manage.py test tests.test_login_flow.AdminLoginFlowTest.test_login_of_staff_without_two_factor_keeps_admin_session --settings=tests.settings
        # ======================================

        # Arrange
        user = UserFactory(password="correct-password", is_superuser=True)

        # Act
        login_response = self.client.post(
            reverse("admin:login"),
            data={"username": user.username, "password": "correct-password", "next": reverse("admin:index")},
        )
        index_response = self.client.get(reverse("admin:index"))

        # Assert
        self.assertRedirects(login_response, reverse("admin:index"), fetch_redirect_response=False)
        self.assertEqual(index_response.status_code, 200)
        self.assertFalse(index_response.context["can_redirect"])
        self.assertEqual(self.client.session["_auth_user_id"], str(user.id))
