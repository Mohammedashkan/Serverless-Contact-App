"""
Serverless Contact Form – AWS Lambda handler
============================================
Architecture:  API Gateway  ->  Lambda  ->  DynamoDB (NoSQL)

GET  /  : returns the contact-us HTML form (frontend)
POST /  : reads the submitted form, saves it into a DynamoDB table,
          and returns the success HTML page.

Environment variables:
    TABLE_NAME   (optional) DynamoDB table name. Defaults to 'ContactMessages'.

The table MUST have a partition key named 'message_id' (String).
"""

import json
import os
import time
import boto3
from urllib.parse import parse_qs, unquote_plus

# DynamoDB resource is created once (reused across warm invocations).
dynamodb = boto3.resource("dynamodb")
TABLE_NAME = os.environ.get("TABLE_NAME", "ContactMessages")
table = dynamodb.Table(TABLE_NAME)


def lambda_handler(event, context):
    """
    Entry point. API Gateway (REST API with Lambda proxy / or HTTP API)
    passes the request through the `event` object.
    """
    try:
        http_method = event.get("httpMethod") or event.get("requestContext", {}) \
            .get("http", {}).get("method", "GET")

        raw_body = event.get("body") or ""
        # API Gateway may base64-encode the form body.
        if event.get("isBase64Encoded"):
            import base64
            raw_body = base64.b64decode(raw_body).decode("utf-8")

        return route(http_method, raw_body)
    except Exception as e:
        # Never leak internals in production, but helpful for a class project.
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": str(e)}),
        }


def route(http_method, raw_body):
    if http_method == "GET":
        return serve_html("contactus.html")

    if http_method == "POST":
        fields = parse_form(raw_body)
        save_to_dynamodb(fields)
        return serve_html("success.html")

    # Any other HTTP verb.
    return {
        "statusCode": 405,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({"error": "Method not allowed"}),
    }


def parse_form(raw_body):
    """
    A submitted form arrives as application/x-www-form-urlencoded, e.g.
        fname=Ashkan&lname=Z&email=a%40b.com&message=Hello+world
    parse_qs decodes the %xx sequences and '+' spaces correctly.
    """
    parsed = parse_qs(raw_body, keep_blank_values=True)

    def first(key):
        values = parsed.get(key, [])
        return values[0] if values else ""

    return {
        "first_name": first("fname"),
        "last_name": first("lname"),
        "email": first("email"),
        "message": first("message"),
    }


def save_to_dynamodb(fields):
    """
    Stores one row per submission. A unique message_id is generated from
    the current timestamp so each submission has its own partition key.
    """
    item = {
        "message_id": str(int(time.time() * 1000)),
        "first_name": fields["first_name"],
        "last_name": fields["last_name"],
        "email": fields["email"],
        "message": fields["message"],
        "submitted_at": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()),
    }
    table.put_item(Item=item)
    return item


def serve_html(filename):
    """Reads one of the bundled HTML files and returns it as the response body."""
    with open(filename, "r", encoding="utf-8") as html_file:
        content = html_file.read()
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "text/html"},
        "body": content,
    }
