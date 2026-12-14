import io
import json
import unittest
from threading import Event
from unittest.mock import patch

from moru.chatgpt import ChatGPTAnswer, ChatGPTError, Subscription, completion


class ChatGPTReplyTests(unittest.TestCase):
    def test_completion_accepts_text_from_the_completed_event(self):
        event = {"type": "response.completed", "response": {"output": [{"content": [{"text": "확인했다냥"}]}]}}
        stream = io.BytesIO(("data: " + json.dumps(event) + "\n\n").encode())
        self.assertEqual(completion(stream, Event()), ChatGPTAnswer("확인했다냥"))

    def test_completion_uses_full_final_text_even_after_earlier_deltas(self):
        full = "1. 첫 질문에 대한 답.\n\n2. 두 번째 질문에 대한 답.\n\n3. 마지막 답!"
        events = (
            {"type": "response.output_text.delta", "delta": "1. 첫 질문"},
            {"type": "response.completed", "response": {"output": [{"content": [{"text": full}]}]}},
        )
        stream = io.BytesIO("\n\n".join("data: " + json.dumps(event) for event in events).encode())
        self.assertEqual(completion(stream, Event()), ChatGPTAnswer(full))

    def test_incomplete_stream_keeps_received_answer_and_explains_the_limit(self):
        events = (
            {"type": "response.output_text.delta", "delta": "받은 문장입니다."},
            {"type": "response.incomplete", "response": {"incomplete_details": {"reason": "max_output_tokens"}}},
        )
        stream = io.BytesIO(("\n\n".join("data: " + json.dumps(event) for event in events) + "\n\n").encode())
        answer = completion(stream, Event())
        self.assertEqual(answer.text, "받은 문장입니다.")
        self.assertIn("답변 길이 한도", answer.notice)

    def test_transport_drop_keeps_received_parts(self):
        def interrupted():
            yield b'data: {"type":"response.output_text.delta","delta":"partial"}\n'
            yield b'\n'
            raise TimeoutError()

        answer = completion(interrupted(), Event())
        self.assertEqual(answer.text, "partial")
        self.assertIn("전송", answer.notice)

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

