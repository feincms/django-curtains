Change log
==========

Next version
~~~~~~~~~~~~

0.9 (2026-12-10)
~~~~~~~~~~~~~~~~

- ``speakeasy`` also accepts the password via basic authentication (with any
  username), so health checks and ``curl -u`` work without exempting paths.

0.8.1 (2026-12-09)
~~~~~~~~~~~~~~~~~~

- Fixed the ``RemovedInDjango2028Warning`` of ``speakeasy`` by signing its
  cookie with SHA256. Existing cookies are invalid, everyone enters the
  password once more.

0.8 (2026-12-07)
~~~~~~~~~~~~~~~~

- Dropped Python<3.10 and Django<4.2, added Django 6.0, 6.1 and Python 3.14,
  3.15.
- Restyled the pages of ``only_staff`` and ``ip_networks_only``. The staff
  login link now redirects back to the requested page.
- Added the ``speakeasy`` middleware which protects the site with a simple
  password form and a session cookie.

0.7 (2025-01-17)
~~~~~~~~~~~~~~~~

- Moved to hatchling, dropped Python<3.9, added Django 4.2, 5.1, 5.2a1, and
  Python 3.10, 3.11, 3.12, 3.13.


`0.6`_ (2022-04-04)
~~~~~~~~~~~~~~~~~~~

.. _0.6: https://github.com/matthiask/django-curtains/compare/0.5...0.6

- Modernized the package, dropped Python<3.8 and Django<3.2.
- Added pre-commit.
- Added ``BASIC_AUTH_EXEMPT`` and ``IP_NETWORKS_EXEMPT`` settings.


`0.5`_ (2021-03-03)
~~~~~~~~~~~~~~~~~~~

.. _0.5: https://github.com/matthiask/django-curtains/compare/0.4...0.5

- Dropped Python<3.6 and Django<2.2.
- Verified support for Django 3.x and Python 3.8 and 3.9.
- Switched to using a declarative setup.
- Switched from Travis CI to GitHub actions.
- Allowed specifying a regex for ``ONLY_STAFF_EXEMPT``.
- Renamed the main branch to ``main``.


`0.4`_ (2019-06-13)
~~~~~~~~~~~~~~~~~~~

- Added a middleware which allows whitelisting IP networks.
- Dropped Python 2 compatibility.


`0.3`_ (2018-09-12)
~~~~~~~~~~~~~~~~~~~

- Added Django 2.1 to the build matrix.
- Reformatted the Python code using black.
- Basic authorization: Fail earlier if there are no credentials.


`0.2`_ (2018-04-06)
~~~~~~~~~~~~~~~~~~~

- Renamed the project to django-curtains, and added a basic
  authorization-using middleware.


`0.1`_ (2018-02-26)
~~~~~~~~~~~~~~~~~~~

- Initial public version.

.. _0.1: https://github.com/matthiask/django-curtains/commit/89bb93c5cdba
.. _0.2: https://github.com/matthiask/django-curtains/compare/0.1...0.2
.. _0.3: https://github.com/matthiask/django-curtains/compare/0.2...0.3
.. _0.4: https://github.com/matthiask/django-curtains/compare/0.3...0.4
