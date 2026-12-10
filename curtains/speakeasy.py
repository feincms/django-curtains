import re
from html import escape

from django.conf import settings
from django.http import HttpResponseRedirect
from django.utils.crypto import constant_time_compare, salted_hmac

from .basic_auth import parse_basic_authorization
from .only_staff import convert_list_to_re
from .page import page_response


COOKIE_NAME = "curtains_speakeasy"
FIELD_NAME = "curtains_speakeasy_password"

SPEAKEASY_FORM = """\
<form method="post">
  %(error)s
  <input type="text" name="username" value="%(host)s"
    autocomplete="username" hidden>
  <input type="password" name="%(field)s" aria-label="Password"
    placeholder="Password" autocomplete="current-password" required autofocus>
  <button type="submit">Enter</button>
</form>
"""


def _token(password):
    return salted_hmac("curtains.speakeasy", password, algorithm="sha256").hexdigest()


def _page(request, *, error=False):
    response = page_response(
        "Password required",
        SPEAKEASY_FORM
        % {
            "error": '<p class="error">Wrong password.</p>' if error else "",
            "host": escape(request.get_host()),
            "field": FIELD_NAME,
        },
        status=401,
    )
    # 401 responses must carry a WWW-Authenticate header. Browsers ignore
    # schemes they do not know, so no basic auth dialog pops up.
    response["WWW-Authenticate"] = 'Form realm="speakeasy"'
    return response


def speakeasy(get_response):
    def middleware(request):
        if exempt := getattr(settings, "SPEAKEASY_EXEMPT", None):
            if re.match(convert_list_to_re(exempt), request.path):
                return get_response(request)

        token = _token(settings.SPEAKEASY_PASSWORD)
        if constant_time_compare(request.COOKIES.get(COOKIE_NAME, ""), token):
            return get_response(request)

        # Clients which cannot fill in the form (health checks, curl -u) send
        # the password with basic authentication. The username is ignored.
        if (header := request.headers.get("Authorization")) and (
            credentials := parse_basic_authorization(header)
        ):
            if len(credentials) == 2 and constant_time_compare(
                credentials[1], settings.SPEAKEASY_PASSWORD
            ):
                return get_response(request)

        if request.method == "POST" and FIELD_NAME in request.POST:
            if constant_time_compare(
                request.POST[FIELD_NAME], settings.SPEAKEASY_PASSWORD
            ):
                # 303: Follow up with a GET to the same URL.
                response = HttpResponseRedirect(request.get_full_path(), status=303)
                # No max_age/expires: A session cookie, gone when the browser
                # is closed.
                response.set_cookie(
                    COOKIE_NAME,
                    token,
                    secure=request.is_secure(),
                    httponly=True,
                    samesite="Lax",
                )
                return response
            return _page(request, error=True)

        return _page(request)

    return middleware
