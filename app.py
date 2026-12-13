"""Signed Mastodon report webhook receiver for advisory human triage."""

import argparse
import hashlib
import hmac
from html.parser import HTMLParser
import json
import os
from wsgiref.simple_server import make_server

from jev import evaluate, normalize
from service import InputError, decide, make_app, open_state


class PlainText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def html_text(value):
    parser = PlainText()
    parser.feed(value)
    return " ".join("".join(parser.parts).split())


def verify_signature(raw, environ, secret):
    header = environ.get("HTTP_X_HUB_SIGNATURE", "")
    if (
        not isinstance(header, str)
        or not header.startswith("sha256=")
        or len(header) != 71
    ):
        return False
    expected = "sha256=" + hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest()
    return hmac.compare_digest(header, expected)


def adapt(payload):
    if not isinstance(payload, dict) or payload.get("event") != "report.created":
        raise InputError("invalid_report_event")
    obj = payload.get("object")
    if not isinstance(obj, dict):
        raise InputError("invalid_report")
    report_id, category, comment = (obj.get(k) for k in ("id", "category", "comment"))
    rules, statuses = obj.get("rules"), obj.get("statuses")
    if (
        not isinstance(report_id, str)
        or not report_id.isdigit()
        or len(report_id) > 32
        or not isinstance(category, str)
        or len(category) > 80
        or not isinstance(comment, str)
        or len(comment) > 5000
        or not isinstance(rules, list)
        or len(rules) > 30
        or not isinstance(statuses, list)
        or len(statuses) > 50
    ):
        raise InputError("invalid_report")
    rule_texts = []
    for rule in rules[:10]:
        if not isinstance(rule, dict) or not isinstance(rule.get("text"), str):
            raise InputError("invalid_rule")
        rule_texts.append(rule["text"][:300])
    post_texts = []
    clipped = any(len(rule["text"]) > 300 for rule in rules[:10])
    for status in statuses[:10]:
        if not isinstance(status, dict) or not isinstance(status.get("content"), str):
            raise InputError("invalid_status")
        clean = html_text(status["content"])
        clipped |= len(clean) > 1200
        post_texts.append(clean[:1200])
    text = (
        "Report category: "
        + category
        + "\nReporter comment: "
        + comment
        + "\nInstance rules: "
        + "; ".join(rule_texts)
        + "\nReported posts: "
        + "; ".join(post_texts)
    )
    if len(text) > 16000:
        raise InputError("report_too_long")
    return (
        "report:" + report_id,
        text,
        {
            "report_id": report_id,
            "category": category,
            "truncated": clipped or len(rules) > 10 or len(statuses) > 10,
        },
    )


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--demo", action="store_true")
    mode.add_argument("--serve", action="store_true")
    parser.add_argument("--state", default=".local/decisions.sqlite")
    args = parser.parse_args()
    with open("examples/policy.json", encoding="utf-8") as source:
        policy = json.load(source)
    if args.demo:
        with open("examples/report.json", encoding="utf-8") as source:
            event = json.load(source)
        with open_state(":memory:") as db:
            print(
                json.dumps(
                    decide(
                        event,
                        adapt,
                        policy,
                        lambda _: normalize("urgent", 0.97, policy),
                        db,
                    ),
                    indent=2,
                )
            )
        return
    key = os.environ["TYPESAFE_API_KEY"]
    secret = os.environ["MASTODON_WEBHOOK_SECRET"]
    if len(secret) < 12:
        raise ValueError("invalid_webhook_secret")
    app = make_app(
        adapt,
        policy,
        lambda text: evaluate(text, policy, key),
        args.state,
        os.environ["JEV_INGEST_TOKEN"],
        signature_checker=lambda raw, environ: verify_signature(raw, environ, secret),
    )
    with make_server("127.0.0.1", int(os.environ.get("PORT", "8100")), app) as server:
        server.serve_forever()


if __name__ == "__main__":
    main()
