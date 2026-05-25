import ipaddress

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.shortcuts import render
from django.views import View

from .models import MezzanineSkynetScannerSettings

# Domain Validation

INVALID_HOSTS = {
    'localhost',
    '127.0.0.1',
    '::1',
    '0.0.0.0',
}


def get_invalid_domain_message(host):
    """
    Returns an error message string if the host is a loopback, private,
    or unspecified address/hostname — otherwise returns None.
    """
    base = f'"{host}" is not a valid domain. Please use your public domain name.'

    if host.lower() in INVALID_HOSTS:
        return base

    try:
        ip = ipaddress.ip_address(host)
        if ip.is_loopback or ip.is_private or ip.is_unspecified:
            return f'IP addresses and local hosts are not supported. {base}'
    except ValueError:
        pass  # host is a real hostname — fine

    return None


# Dashboard View

class ScannerDashboardView(View):
    """
    Standalone scanner dashboard view for Mezzanine.
    Can be used outside the admin panel via direct URL routing.
    """
    template_name = 'mezzanine_skynetaccessibility_scanner/admin_dashboard.html'

    def get(self, request, *args, **kwargs):
        scheme = 'https' if request.is_secure() else 'http'

        try:
            raw_host = request.get_host()
        except Exception:
            raw_host = request.META.get('HTTP_HOST', 'localhost')

        host   = raw_host.split(':')[0]
        domain = f'{scheme}://{host}'

        invalid_domain_message = get_invalid_domain_message(host)

        cfg = MezzanineSkynetScannerSettings.objects.first()

        # ── Resolve the logged-in user's real email ───────────────────────────
        # The Skynet external API has no access to Mezzanine's session, so it
        # cannot return the real user email — it falls back to no-reply@domain.
        # We pass the Django user's email into the template so the JS can seed
        # appData.userDataEmail before the "Add Email" toggle visibility check.
        user_email = ''
        if request.user.is_authenticated:
            user_email = request.user.email or ''

        context = {
            'cfg':                    cfg,
            'domain':                 domain,
            'website_id':             cfg.website_id if cfg else '',
            'csrf_token':             get_token(request),
            'invalid_domain_message': invalid_domain_message,
            'user_email':             user_email,   # ← NEW
        }
        return render(request, self.template_name, context)