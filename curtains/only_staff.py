import re
from html import escape
from urllib.parse import urlencode

from django.conf import settings

from .page import page_response


def convert_list_to_re(exempt):
    if isinstance(exempt, (tuple, list)):
        return "|".join("^%s" % re.escape(path) for path in exempt)
    return exempt


ONLY_STAFF_BODY = """\
<p>Sorry, this site is not open to the public yet.</p>
<p>Please log in with your staff account to continue.</p>
<a class="button" href="%(login_url)s">Log in</a>
"""


def _only_staff_exempt():
    return convert_list_to_re(
        getattr(settings, "ONLY_STAFF_EXEMPT", r"^/admin|^/accounts")
    )


def only_staff(get_response):
    def middleware(request):
        if re.match(_only_staff_exempt(), request.path):
            return get_response(request)
        elif not request.user.is_staff:
            login_url = "/admin/login/?" + urlencode({"next": request.get_full_path()})
            return page_response(
                "Only staff allowed",
                ONLY_STAFF_BODY % {"login_url": escape(login_url)},
                status=403,
            )

        return get_response(request)

    return middleware
