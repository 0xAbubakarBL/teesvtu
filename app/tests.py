from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase

from .integrations import cps_headers
from .views import paystack_headers


class ProviderConfigurationTests(SimpleTestCase):
    def test_cps_headers_use_configured_api_key(self):
        with self.settings(CPS_API_KEY="test-cps-key"):
            self.assertEqual(cps_headers()["apikey"], "test-cps-key")

    def test_cps_headers_reject_missing_api_key(self):
        with self.settings(CPS_API_KEY=""):
            with self.assertRaises(ImproperlyConfigured):
                cps_headers()

    def test_paystack_headers_use_configured_secret_key(self):
        with self.settings(PAYSTACK_SECRET_KEY="test-paystack-key"):
            self.assertEqual(
                paystack_headers()["Authorization"],
                "Bearer test-paystack-key",
            )

    def test_paystack_headers_reject_missing_secret_key(self):
        with self.settings(PAYSTACK_SECRET_KEY=""):
            with self.assertRaises(ImproperlyConfigured):
                paystack_headers()
