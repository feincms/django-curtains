import base64
import warnings

from django.conf import settings
from django.test import TestCase
from django.test.utils import override_settings

from curtains.speakeasy import COOKIE_NAME, FIELD_NAME


@override_settings(
    MIDDLEWARE=["curtains.middleware.speakeasy"] + settings.MIDDLEWARE,
    SPEAKEASY_PASSWORD="swordfish",
)
class Speakeasy(TestCase):
    def test_middleware(self):
        response = self.client.get("/answer/")
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response["WWW-Authenticate"], 'Form realm="speakeasy"')
        self.assertEqual(response["Cache-Control"], "no-store")
        self.assertContains(response, 'type="password"', status_code=401)
        self.assertContains(
            response, 'autocomplete="current-password"', status_code=401
        )
        self.assertNotIn(COOKIE_NAME, response.cookies)

        response = self.client.post("/answer/?a=b", {FIELD_NAME: "wrong"})
        self.assertContains(response, "Wrong password", status_code=401)
        self.assertNotIn(COOKIE_NAME, response.cookies)

        response = self.client.post("/answer/?a=b", {FIELD_NAME: "swordfish"})
        self.assertEqual(response.status_code, 303)
        self.assertEqual(response["Location"], "/answer/?a=b")
        cookie = response.cookies[COOKIE_NAME]
        self.assertTrue(cookie["httponly"])
        self.assertEqual(cookie["samesite"], "Lax")
        # Session cookie: Gone when the browser is closed
        self.assertEqual(cookie["max-age"], "")
        self.assertEqual(cookie["expires"], "")

        response = self.client.get("/answer/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, b"42")

    def test_no_deprecation_warning(self):
        # Django 6.1 deprecates salted_hmac() without an explicit algorithm
        with warnings.catch_warnings():
            warnings.simplefilter("error")
            self.client.post("/answer/", {FIELD_NAME: "swordfish"})
            self.assertEqual(self.client.get("/answer/").status_code, 200)

    def test_forged_cookie(self):
        self.client.cookies[COOKIE_NAME] = "swordfish"
        response = self.client.get("/answer/")
        self.assertEqual(response.status_code, 401)

    def test_password_change_invalidates_cookie(self):
        self.client.post("/answer/", {FIELD_NAME: "swordfish"})
        self.assertEqual(self.client.get("/answer/").status_code, 200)

        with self.settings(SPEAKEASY_PASSWORD="marlin"):
            self.assertEqual(self.client.get("/answer/").status_code, 401)

    @override_settings(SPEAKEASY_EXEMPT=r"^/answer/")
    def test_exempt_re(self):
        response = self.client.get("/answer/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, b"42")

        response = self.client.get("/other/")
        self.assertEqual(response.status_code, 401)

    @override_settings(SPEAKEASY_EXEMPT=["/answer/"])
    def test_exempt_list(self):
        self.assertEqual(self.client.get("/answer/").status_code, 200)
        self.assertEqual(self.client.get("/other/").status_code, 401)

    def test_basic_auth(self):
        def auth(value):
            return {"Authorization": "Basic " + base64.b64encode(value).decode()}

        response = self.client.get("/answer/", headers=auth(b"preview:swordfish"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, b"42")
        self.assertNotIn(COOKIE_NAME, response.cookies)

        # Any username
        response = self.client.get("/answer/", headers=auth(b":swordfish"))
        self.assertEqual(response.status_code, 200)

        for value in (b"preview:wrong", b"swordfish", b"swordfish:"):
            with self.subTest(value=value):
                response = self.client.get("/answer/", headers=auth(value))
                self.assertEqual(response.status_code, 401)
                # Still the form, no basic auth dialog in browsers
                self.assertEqual(
                    response["WWW-Authenticate"], 'Form realm="speakeasy"'
                )

        response = self.client.get(
            "/answer/", headers={"Authorization": "Bearer swordfish"}
        )
        self.assertEqual(response.status_code, 401)
        response = self.client.get(
            "/answer/", headers={"Authorization": "Basic !!!"}
        )
        self.assertEqual(response.status_code, 401)
