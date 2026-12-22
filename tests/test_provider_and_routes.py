import io
import unittest
from unittest.mock import Mock, patch

import requests
from PIL import Image

import study_app as sa


class ProviderTests(unittest.TestCase):
    def test_selected_provider_dispatches_without_changing_call_ollama_api(self):
        with patch.object(sa, "LLM_PROVIDER", "gemini"), patch.object(
            sa, "_call_provider", return_value="provider response"
        ) as call_provider:
            answer = sa.call_ollama("prompt", system_prompt="system", retries=2)
        self.assertEqual(answer, "provider response")
        call_provider.assert_called_once_with("gemini", "prompt", "system", 2)

    def test_gemini_request_uses_api_key_and_extracts_text(self):
        response = Mock(ok=True)
        response.json.return_value = {
            "candidates": [{"content": {"parts": [{"text": "generated response"}]}}]
        }
        with patch.object(sa, "GEMINI_API_KEY", "test-key"), patch.object(
            sa.requests, "post", return_value=response
        ) as post:
            answer = sa._call_gemini("question", "system")
        self.assertEqual(answer, "generated response")
        args, kwargs = post.call_args
        self.assertIn(":generateContent", args[0])
        self.assertEqual(kwargs["headers"]["x-goog-api-key"], "test-key")
        self.assertEqual(kwargs["json"]["systemInstruction"]["parts"][0]["text"], "system")

    def test_openai_compatible_request_uses_chat_completion_shape(self):
        response = Mock(ok=True)
        response.json.return_value = {
            "choices": [{"message": {"content": "generated response"}}]
        }
        with patch.object(sa, "OPENAI_API_KEY", "test-key"), patch.object(
            sa.requests, "post", return_value=response
        ) as post:
            answer = sa._call_openai_compatible("question", "system")
        self.assertEqual(answer, "generated response")
        args, kwargs = post.call_args
        self.assertEqual(args[0], sa.OPENAI_BASE_URL + "/chat/completions")
        self.assertEqual(kwargs["headers"]["Authorization"], "Bearer test-key")
        self.assertEqual(kwargs["json"]["messages"][0], {"role": "system", "content": "system"})

    def test_missing_selected_provider_key_is_actionable(self):
        with patch.object(sa, "GEMINI_API_KEY", ""):
            with self.assertRaisesRegex(sa.ProviderError, "GEMINI_API_KEY"):
                sa._call_gemini("question", None)
        with patch.object(sa, "OPENAI_API_KEY", ""):
            with self.assertRaisesRegex(sa.ProviderError, "OPENAI_API_KEY"):
                sa._call_openai_compatible("question", None)

    def test_alternate_provider_http_errors_are_mapped(self):
        for status, marker in ((401, "401"), (402, "402"), (429, "429")):
            response = Mock(ok=False, status_code=status)
            response.json.return_value = {"error": {"message": "provider error"}}
            with patch.object(sa, "GEMINI_API_KEY", "test-key"), patch.object(
                sa.requests, "post", return_value=response
            ):
                with self.assertRaises(sa.ProviderError) as raised:
                    sa._call_gemini("question", None)
            self.assertEqual(raised.exception.status_code, status)
            self.assertIn(marker, str(raised.exception))

    def test_402_uses_explicit_fallback_and_without_it_surfaces_error(self):
        primary_error = sa.ProviderError("ollama", "Ollama billing issue (402)", 402)
        with patch.object(sa, "LLM_PROVIDER", "ollama"), patch.object(
            sa, "LLM_FALLBACK_PROVIDER", ""
        ), patch.object(sa, "_call_provider", side_effect=primary_error):
            with self.assertRaisesRegex(sa.ProviderError, "402"):
                sa.call_ollama("prompt")

        with patch.object(sa, "LLM_PROVIDER", "ollama"), patch.object(
            sa, "LLM_FALLBACK_PROVIDER", "gemini"
        ), patch.object(
            sa,
            "_call_provider",
            side_effect=[primary_error, "fallback response"],
        ) as call_provider:
            answer = sa.call_ollama("prompt", system_prompt="system")
        self.assertEqual(answer, "fallback response")
        self.assertEqual(call_provider.call_args_list[1].args, ("gemini", "prompt", "system", sa.AI_MAX_RETRIES))

    def test_ollama_client_sets_bearer_header_for_cloud_key(self):
        with patch.object(sa, "OLLAMA_URL", "https://ollama.com"), patch.object(sa, "OLLAMA_API_KEY", "test-key"), patch.object(sa.ollama, "Client") as client:
            sa.get_ollama_client()
            client.assert_called_once_with(host="https://ollama.com", headers={"Authorization": "Bearer test-key"})

    def test_ollama_client_has_no_auth_header_locally_without_key(self):
        with patch.object(sa, "OLLAMA_URL", "http://127.0.0.1:11434"), patch.object(sa, "OLLAMA_API_KEY", ""), patch.object(sa.ollama, "Client") as client:
            sa.get_ollama_client()
            client.assert_called_once_with(host="http://127.0.0.1:11434")

    def test_cloud_health_requires_key(self):
        with patch.object(sa, "LLM_PROVIDER", "ollama"), patch.object(sa, "OLLAMA_URL", "https://ollama.com"), patch.object(sa, "OLLAMA_API_KEY", ""):
            ok, message = sa.ollama_health_status()
        self.assertFalse(ok)
        self.assertIn("OLLAMA_API_KEY", message)

    def test_cloud_health_sends_bearer_header_and_accepts_200(self):
        response = Mock(status_code=200)
        with patch.object(sa, "LLM_PROVIDER", "ollama"), patch.object(sa, "OLLAMA_URL", "https://ollama.com"), patch.object(sa, "OLLAMA_API_KEY", "test-key"), patch.object(sa.requests, "get", return_value=response) as get:
            ok, message = sa.ollama_health_status()
        self.assertTrue(ok)
        get.assert_called_once_with("https://ollama.com/api/tags", headers={"Authorization": "Bearer test-key"}, timeout=5)
        self.assertIn("available", message)

    def test_health_error_mapping_401_402_and_429(self):
        self.assertIn("401", sa.map_provider_error(401, "unauthorized"))
        self.assertIn("402", sa.map_provider_error(402, "insufficient credits"))
        self.assertIn("429", sa.map_provider_error(429, "rate limit"))

    def test_health_maps_http_statuses(self):
        for status, marker in ((401, "401"), (402, "402"), (429, "429")):
            response = Mock(status_code=status)
            response.json.return_value = {"error": "provider failure"}
            response.text = "provider failure"
            with patch.object(sa, "LLM_PROVIDER", "ollama"), patch.object(sa.requests, "get", return_value=response):
                ok, message = sa.ollama_health_status()
            self.assertFalse(ok)
            self.assertIn(marker, message)

    def test_health_maps_timeout_and_network_errors(self):
        with patch.object(sa, "LLM_PROVIDER", "ollama"), patch.object(sa.requests, "get", side_effect=requests.Timeout("slow")):
            ok, message = sa.ollama_health_status()
        self.assertFalse(ok)
        self.assertIn("timed out", message)

        with patch.object(sa, "LLM_PROVIDER", "ollama"), patch.object(sa.requests, "get", side_effect=requests.ConnectionError("connection refused")):
            ok, message = sa.ollama_health_status()
        self.assertFalse(ok)
        self.assertIn("Could not reach", message)

    def test_non_ollama_health_does_not_probe_local_ollama(self):
        with patch.object(sa, "LLM_PROVIDER", "gemini"), patch.object(
            sa, "GEMINI_API_KEY", "test-key"
        ), patch.object(sa.requests, "get") as get:
            healthy, message = sa.ollama_health_status()
        self.assertTrue(healthy)
        self.assertIn("skipped", message)
        get.assert_not_called()

    def test_ollama_402_points_to_dotenv_provider_switch(self):
        message = sa.map_provider_error(402, "payment required", "ollama")
        self.assertIn("LLM_PROVIDER=gemini", message)
        self.assertIn(".env", message)


class RouteTests(unittest.TestCase):
    def setUp(self):
        sa.app.testing = True
        self.client = sa.app.test_client()

    def test_home_and_login_routes(self):
        self.assertEqual(self.client.get("/").status_code, 302)
        self.assertEqual(self.client.get("/login").status_code, 200)
        self.assertEqual(self.client.get("/register").status_code, 200)

    def test_chat_route_with_mocked_ai_and_image(self):
        with self.client.session_transaction() as sess:
            sess["username"] = "tester"

        buffer = io.BytesIO()
        Image.new("RGB", (16, 16), color="white").save(buffer, format="PNG")
        buffer.seek(0)

        with patch.object(sa, "call_ollama", return_value="mocked answer"):
            response = self.client.post("/chat", data={"question": "", "attachment": (buffer, "test.png")}, content_type="multipart/form-data")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"mocked answer", response.data)

    def test_generate_and_submit_routes_with_mocked_ai(self):
        with self.client.session_transaction() as sess:
            sess["username"] = "tester"

        payload = '[{"question":"Test?","options":["A","B","C","D"],"answer":"A"}]'
        with patch.object(sa, "call_ollama", return_value=payload):
            response = self.client.post("/generate_quiz", data={"topic": "Test", "difficulty": "Easy", "count": "1"})
        self.assertIn(response.status_code, (200, 302))
        if response.status_code == 302:
            response = self.client.get(response.headers["Location"])
        self.assertEqual(response.status_code, 200)

        response = self.client.post("/submit_quiz", data={"q1": "A"})
        self.assertIn(response.status_code, (200, 302))

    def test_api_provider_error_page_does_not_show_local_ollama_commands(self):
        with self.client.session_transaction() as sess:
            sess["username"] = "tester"

        with patch.object(sa, "LLM_PROVIDER", "gemini"), patch.object(
            sa, "call_ollama", side_effect=RuntimeError("Gemini quota exhausted (402)")
        ):
            response = self.client.post(
                "/generate_quiz",
                data={"topic": "Test", "difficulty": "Easy", "count": "1"},
            )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"LLM_PROVIDER=gemini", response.data)
        self.assertIn(b"GEMINI_API_KEY", response.data)
        self.assertIn(b"LLM_MODEL=gemini-3.5-flash-lite", response.data)
        self.assertNotIn(b"ollama serve", response.data)
        self.assertNotIn(b"ollama pull llama3.2", response.data)


if __name__ == "__main__":
    unittest.main()
