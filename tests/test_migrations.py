from io import StringIO

from django.core.management import call_command
from django.test import TestCase


class MigrationsTest(TestCase):
    # ======================================
    # python manage.py test tests.test_migrations.MigrationsTest --settings=tests.settings
    # ======================================

    def test_models_have_no_missing_migrations(self) -> None:
        # ======================================
        # python manage.py test tests.test_migrations.MigrationsTest.test_models_have_no_missing_migrations --settings=tests.settings
        # ======================================

        # Arrange
        command_output = StringIO()

        # Act
        call_command("makemigrations", "admin_two_factor", "--check", "--dry-run", stdout=command_output)

        # Assert
        self.assertIn("No changes detected", command_output.getvalue())
