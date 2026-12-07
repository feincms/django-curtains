import ipaddress
import re
from html import escape

from django.conf import settings

from .page import page_response


IP_NETWORKS = [
    ipaddress.ip_network(spec)
    for spec in getattr(settings, "IP_NETWORKS", ["127.0.0.0/8"])
]

BLOCKED_BODY = """\
<p>Your IP address %s is not on the allowlist, sorry.</p>
"""


def visitor_ip_address(request):
    x_forwarded_for = request.headers.get("X-Forwarded-For")

    if x_forwarded_for:
        ip = x_forwarded_for.split(",")[0]
    else:
        ip = request.META.get("REMOTE_ADDR")
    return ip


def ip_networks_only(get_response):
    def middleware(request):
        if exempt := getattr(settings, "IP_NETWORKS_EXEMPT", None):
            if re.match(exempt, request.path):
                return get_response(request)

        ip = ipaddress.ip_address(visitor_ip_address(request))
        if any(ip in network for network in IP_NETWORKS):
            return get_response(request)
        return page_response(
            "Unexpected IP address", BLOCKED_BODY % escape(str(ip)), status=403
        )

    return middleware
