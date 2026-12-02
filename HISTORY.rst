.. :changelog:

History
-------

1.0.0 (unreleased)
__________________

* Breaking: requires Django 4.2 or 5.2 and Python 3.10 to 3.14; Django 1.x, 2.x and 3.x are no longer supported.
* ``pyotp`` is capped below 2.12, which rejects the 80-bit secrets this package stores: with 2.12 users who already
  enabled two-factor authentication could no longer log in.
* The QR code is generated again with ``pyotp`` 2.11, which made the account name of ``provisioning_uri``
  keyword-only.
* The app pins ``default_auto_field`` to ``AutoField``, so a project with ``DEFAULT_AUTO_FIELD = BigAutoField`` no
  longer generates a migration for it.
* Docker development environment under ``infra/dev`` and a test suite under ``tests/``, run by tox against the
  installed package on Django 4.2 (Python 3.10 to 3.12) and Django 5.2 (Python 3.10 to 3.14).

0.1.1
_____

* Last release of the upstream project, supporting Django 1.x to 3.2.
