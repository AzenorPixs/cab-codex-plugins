import os
from ipaddress import ip_address

from django.core.asgi import get_asgi_application
from django.core.exceptions import DisallowedHost
from django.core.handlers.asgi import ASGIRequest
from django.http.request import split_domain_port

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'cab_platform.settings')


class CabRequest(ASGIRequest):
    def get_host(self):
        try:
            return super().get_host()
        except DisallowedHost:
            # L’adresse locale vient du socket accepté, jamais d’un en-tête proxy.
            server = self.scope.get('server')
            raw_host = self.META.get('HTTP_HOST', '')
            domain, port = split_domain_port(raw_host)
            if server and domain and (not port or port == str(server[1])):
                try:
                    local = ip_address(server[0])
                    requested = ip_address(domain.strip('[]'))
                except ValueError:
                    pass
                else:
                    if requested in (local, getattr(local, 'ipv4_mapped', None)):
                        return raw_host
            raise


application = get_asgi_application()
application.request_class = CabRequest
