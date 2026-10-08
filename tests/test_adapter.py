import hashlib
import hmac
import io
import json
from pathlib import Path
import tempfile
import unittest

from app import adapt, verify_signature
from jev import normalize
from service import decide, make_app, open_state


class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.event = json.loads(Path("examples/report.json").read_text())
        self.policy = json.loads(Path("examples/policy.json").read_text())

    def test_html_is_plain_text_and_metadata_excludes_content(self):
        _, text, metadata = adapt(self.event)
        self.assertIn("I will hurt you", text)
        self.assertNotIn("<p>", text)
        self.assertNotIn("comment", metadata)

    def test_signed_webhook_accepts_only_correct_hmac(self):
        raw = json.dumps(self.event).encode()
        secret = "synthetic-webhook-secret"
        header = "sha256=" + hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest()
        self.assertTrue(verify_signature(raw, {"HTTP_X_HUB_SIGNATURE": header}, secret))
        self.assertFalse(
            verify_signature(raw + b" ", {"HTTP_X_HUB_SIGNATURE": header}, secret)
        )
        with tempfile.TemporaryDirectory() as folder:
            app = make_app(
                adapt,
                self.policy,
                lambda _: normalize("urgent", 0.97, self.policy),
                str(Path(folder) / "state.sqlite"),
                "0123456789abcdef",
                signature_checker=lambda body, env: verify_signature(body, env, secret),
            )

            def call(signature):
                status = []
                environ = {
                    "REQUEST_METHOD": "POST",
                    "PATH_INFO": "/decide",
                    "HTTP_X_HUB_SIGNATURE": signature,
                    "CONTENT_LENGTH": str(len(raw)),
                    "wsgi.input": io.BytesIO(raw),
                }
                b"".join(app(environ, lambda code, headers: status.append(code)))
                return status[0]

            self.assertEqual(call("sha256=" + "0" * 64), "401 Unauthorized")
            self.assertEqual(call(header), "200 OK")

    def test_large_report_goes_to_review_without_jev(self):
        event = json.loads(json.dumps(self.event))
        event["object"]["statuses"] *= 11
        with open_state(":memory:") as db:
            result = decide(
                event, adapt, self.policy, lambda _: self.fail("Jev should not run"), db
            )
        self.assertEqual(result["outcome"], "review")
        self.assertTrue(result["metadata"]["truncated"])
