import io
import json
import unittest
from threading import Event
from unittest.mock import patch

from moru.chatgpt import ChatGPTError, Subscription, completion


class ChatGPTReplyTests(unittest.TestCase):
    def test_completion_accepts_text_from_the_completed_event(self):
        event = {"type": "response.completed", "response": {"output": [{"content": [{"text": "확인했다냥"}]}]}}
        stream = io.BytesIO(("data: " + json.dumps(event) + "\n\n").encode())
        self.assertEqual(completion(stream, Event()), "확인했다냥")

    def test_stream_reports_subscription_quota(self):
        stream = io.BytesIO(b'data: {"type":"response.failed","response":{"error":{"code":'
                            b'"subscription_sharing_usage_limit_exceeded"}}}\n\n')
        with self.assertRaises(ChatGPTError) as caught:
            completion(stream, Event())
        self.assertEqual(caught.exception.code, "subscription_sharing_usage_limit_exceeded")
        self.assertIn("사용량", str(caught.exception))

    def test_catalog_retries_once_after_http_401(self):
        subscription = object.__new__(Subscription)
        denied = ChatGPTError("login", status=401)
        catalog = {"models": [{"slug": "gpt-test", "display_name": "Test", "visibility": "list"}]}
        response = io.BytesIO(json.dumps(catalog).encode())
        with patch.object(subscription, "token", side_effect=("old", "new")) as token, patch(
            "moru.chatgpt.request", side_effect=(denied, response)
        ) as request:
            self.assertEqual(subscription.models("account", Event()), [("gpt-test", "Test")])
        self.assertEqual(request.call_count, 2)
        token.assert_called_with("account", refresh_now=True)

