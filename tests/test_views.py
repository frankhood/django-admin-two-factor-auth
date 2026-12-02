import datetime
from urllib.parse import urlencode

import pyotp
from django.test import Client, TransactionTestCase
from django.urls import reverse
from freezegun import freeze_time

from tests.factories import TwoFactorVerificationFactory, UserFactory


class TwoStepVerificationPostTest(TransactionTestCase):
    # ======================================
    # python manage.py test tests.test_views.TwoStepVerificationPostTest --settings=tests.settings
    # ======================================

    def test_post_without_credentials_is_invalid(self) -> None:
        # ======================================
        # python manage.py test tests.test_views.TwoStepVerificationPostTest.test_post_without_credentials_is_invalid --settings=tests.settings
        # ======================================

        # Arrange
        request_body = urlencode({"username": "admin"})

        # Act
        response = self.client.post(
            reverse("two_factor:verification"), data=request_body, content_type="application/x-www-form-urlencoded"
        )

        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"is_valid": False, "message": "required username/password"})

    def test_post_staff_with_active_two_factor_is_valid(self) -> None:
        # ======================================
        # python manage.py test tests.test_views.TwoStepVerificationPostTest.test_post_staff_with_active_two_factor_is_valid --settings=tests.settings
        # ======================================

        # Arrange
        verification = TwoFactorVerificationFactory(user__password="correct-password")
        request_body = urlencode({"username": verification.user.username, "password": "correct-password"})

        # Act
        response = self.client.post(
            reverse("two_factor:verification"), data=request_body, content_type="application/x-www-form-urlencoded"
        )

        # Assert
        self.assertEqual(response.json(), {"is_valid": True, "message": "ok"})

    def test_post_staff_without_two_factor_is_invalid(self) -> None:
        # ======================================
        # python manage.py test tests.test_views.TwoStepVerificationPostTest.test_post_staff_without_two_factor_is_invalid --settings=tests.settings
        # ======================================

        # Arrange
        user = UserFactory(password="correct-password")
        request_body = urlencode({"username": user.username, "password": "correct-password"})

        # Act
        response = self.client.post(
            reverse("two_factor:verification"), data=request_body, content_type="application/x-www-form-urlencoded"
        )

        # Assert
        self.assertEqual(response.json(), {"is_valid": False, "message": "maybe something wrong"})

    def test_post_staff_with_inactive_two_factor_is_invalid(self) -> None:
        # ======================================
        # python manage.py test tests.test_views.TwoStepVerificationPostTest.test_post_staff_with_inactive_two_factor_is_invalid --settings=tests.settings
        # ======================================

        # Arrange
        verification = TwoFactorVerificationFactory(user__password="correct-password", secret=None, is_active=False)
        request_body = urlencode({"username": verification.user.username, "password": "correct-password"})

        # Act
        response = self.client.post(
            reverse("two_factor:verification"), data=request_body, content_type="application/x-www-form-urlencoded"
        )

        # Assert
        self.assertEqual(response.json(), {"is_valid": False, "message": "maybe something wrong"})

    def test_post_wrong_password_is_invalid(self) -> None:
        # ======================================
        # python manage.py test tests.test_views.TwoStepVerificationPostTest.test_post_wrong_password_is_invalid --settings=tests.settings
        # ======================================

        # Arrange
        verification = TwoFactorVerificationFactory(user__password="correct-password")
        request_body = urlencode({"username": verification.user.username, "password": "wrong-password"})

        # Act
        response = self.client.post(
            reverse("two_factor:verification"), data=request_body, content_type="application/x-www-form-urlencoded"
        )

        # Assert
        self.assertEqual(response.json(), {"is_valid": False, "message": "maybe something wrong"})

    def test_post_non_staff_with_active_two_factor_is_invalid(self) -> None:
        # ======================================
        # python manage.py test tests.test_views.TwoStepVerificationPostTest.test_post_non_staff_with_active_two_factor_is_invalid --settings=tests.settings
        # ======================================

        # Arrange
        verification = TwoFactorVerificationFactory(user__password="correct-password", user__is_staff=False)
        request_body = urlencode({"username": verification.user.username, "password": "correct-password"})

        # Act
        response = self.client.post(
            reverse("two_factor:verification"), data=request_body, content_type="application/x-www-form-urlencoded"
        )

        # Assert
        self.assertEqual(response.json(), {"is_valid": False, "message": "maybe something wrong"})


class TwoStepVerificationPutTest(TransactionTestCase):
    # ======================================
    # python manage.py test tests.test_views.TwoStepVerificationPutTest --settings=tests.settings
    # ======================================

    @freeze_time("2026-12-02 10:00:15")
    def test_put_valid_code_stores_two_step_session(self) -> None:
        # ======================================
        # python manage.py test tests.test_views.TwoStepVerificationPutTest.test_put_valid_code_stores_two_step_session --settings=tests.settings
        # ======================================

        # Arrange
        verification = TwoFactorVerificationFactory(user__password="correct-password")
        request_body = urlencode(
            {
                "username": verification.user.username,
                "password": "correct-password",
                "code": pyotp.TOTP(verification.secret).now(),
            }
        )

        # Act
        response = self.client.put(
            reverse("two_factor:verification"), data=request_body, content_type="application/x-www-form-urlencoded"
        )

        # Assert
        self.assertEqual(response.json(), {"is_valid": True, "message": "ok"})
        self.assertIn(f"two_step_{verification.user.id}", self.client.session)

    @freeze_time("2026-12-02 10:00:15")
    def test_put_code_of_previous_time_window_is_invalid(self) -> None:
        # ======================================
        # python manage.py test tests.test_views.TwoStepVerificationPutTest.test_put_code_of_previous_time_window_is_invalid --settings=tests.settings
        # ======================================

        # Arrange
        verification = TwoFactorVerificationFactory(user__password="correct-password")
        expired_code = pyotp.TOTP(verification.secret).at(datetime.datetime.now() - datetime.timedelta(seconds=30))
        request_body = urlencode(
            {"username": verification.user.username, "password": "correct-password", "code": expired_code}
        )

        # Act
        response = self.client.put(
            reverse("two_factor:verification"), data=request_body, content_type="application/x-www-form-urlencoded"
        )

        # Assert
        self.assertEqual(response.json(), {"is_valid": False, "message": "please provide a valid code"})
        self.assertNotIn(f"two_step_{verification.user.id}", self.client.session)

    def test_put_without_code_is_invalid(self) -> None:
        # ======================================
        # python manage.py test tests.test_views.TwoStepVerificationPutTest.test_put_without_code_is_invalid --settings=tests.settings
        # ======================================

        # Arrange
        verification = TwoFactorVerificationFactory(user__password="correct-password")
        request_body = urlencode({"username": verification.user.username, "password": "correct-password"})

        # Act
        response = self.client.put(
            reverse("two_factor:verification"), data=request_body, content_type="application/x-www-form-urlencoded"
        )

        # Assert
        self.assertEqual(
            response.json(), {"is_valid": False, "message": "provide a valid code. The code is required."}
        )

    @freeze_time("2026-12-02 10:00:15")
    def test_put_without_csrf_token_is_forbidden(self) -> None:
        # ======================================
        # python manage.py test tests.test_views.TwoStepVerificationPutTest.test_put_without_csrf_token_is_forbidden --settings=tests.settings
        # ======================================

        # Arrange
        verification = TwoFactorVerificationFactory(user__password="correct-password")
        csrf_checking_client = Client(enforce_csrf_checks=True)
        request_body = urlencode(
            {
                "username": verification.user.username,
                "password": "correct-password",
                "code": pyotp.TOTP(verification.secret).now(),
            }
        )

        # Act
        response = csrf_checking_client.put(
            reverse("two_factor:verification"), data=request_body, content_type="application/x-www-form-urlencoded"
        )

        # Assert
        self.assertEqual(response.status_code, 403)

    @freeze_time("2026-12-02 10:00:15")
    def test_put_with_csrf_token_header_is_accepted(self) -> None:
        # ======================================
        # python manage.py test tests.test_views.TwoStepVerificationPutTest.test_put_with_csrf_token_header_is_accepted --settings=tests.settings
        # ======================================

        # Arrange
        verification = TwoFactorVerificationFactory(user__password="correct-password")
        csrf_checking_client = Client(enforce_csrf_checks=True)
        login_page_response = csrf_checking_client.get(reverse("admin:login"))
        login_form_csrf_token = str(login_page_response.context["csrf_token"])
        request_body = urlencode(
            {
                "username": verification.user.username,
                "password": "correct-password",
                "code": pyotp.TOTP(verification.secret).now(),
            }
        )

        # Act
        response = csrf_checking_client.put(
            reverse("two_factor:verification"),
            data=request_body,
            content_type="application/x-www-form-urlencoded",
            HTTP_X_CSRFTOKEN=login_form_csrf_token,
        )

        # Assert
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"is_valid": True, "message": "ok"})
