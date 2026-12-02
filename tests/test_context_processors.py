from django.test import TransactionTestCase
from django.urls import reverse

from admin_two_factor.utils import set_expire
from tests.factories import TwoFactorVerificationFactory, UserFactory


class VerificationContextProcessorTest(TransactionTestCase):
    # ======================================
    # python manage.py test tests.test_context_processors.VerificationContextProcessorTest --settings=tests.settings
    # ======================================

    def test_active_two_factor_without_session_logs_out(self) -> None:
        # ======================================
        # python manage.py test tests.test_context_processors.VerificationContextProcessorTest.test_active_two_factor_without_session_logs_out --settings=tests.settings
        # ======================================

        # Arrange
        verification = TwoFactorVerificationFactory(user__is_superuser=True)
        self.client.force_login(verification.user)

        # Act
        response = self.client.get(reverse("admin:index"))

        # Assert
        self.assertTrue(response.context["can_redirect"])
        self.assertContains(response, "location.reload();")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_active_two_factor_with_valid_session_stays_logged_in(self) -> None:
        # ======================================
        # python manage.py test tests.test_context_processors.VerificationContextProcessorTest.test_active_two_factor_with_valid_session_stays_logged_in --settings=tests.settings
        # ======================================

        # Arrange
        verification = TwoFactorVerificationFactory(user__is_superuser=True)
        self.client.force_login(verification.user)
        session = self.client.session
        session[f"two_step_{verification.user.id}"] = {"expire": set_expire()["time"]}
        session.save()

        # Act
        response = self.client.get(reverse("admin:index"))

        # Assert
        self.assertFalse(response.context["can_redirect"])
        self.assertNotContains(response, "location.reload();")
        self.assertEqual(self.client.session["_auth_user_id"], str(verification.user.id))

    def test_active_two_factor_with_expired_session_logs_out(self) -> None:
        # ======================================
        # python manage.py test tests.test_context_processors.VerificationContextProcessorTest.test_active_two_factor_with_expired_session_logs_out --settings=tests.settings
        # ======================================

        # Arrange
        verification = TwoFactorVerificationFactory(user__is_superuser=True)
        self.client.force_login(verification.user)
        session = self.client.session
        session[f"two_step_{verification.user.id}"] = {"expire": 0}
        session.save()

        # Act
        response = self.client.get(reverse("admin:index"))

        # Assert
        self.assertTrue(response.context["can_redirect"])
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_staff_without_two_factor_stays_logged_in(self) -> None:
        # ======================================
        # python manage.py test tests.test_context_processors.VerificationContextProcessorTest.test_staff_without_two_factor_stays_logged_in --settings=tests.settings
        # ======================================

        # Arrange
        user = UserFactory(is_superuser=True)
        self.client.force_login(user)

        # Act
        response = self.client.get(reverse("admin:index"))

        # Assert
        self.assertFalse(response.context["can_redirect"])
        self.assertEqual(self.client.session["_auth_user_id"], str(user.id))
