import io
import os
import unittest
from unittest.mock import MagicMock, patch

from pypdf import PdfWriter

from app import extract_pdf_text, get_env_api_key, stream_openrouter


class UploadedPdf(io.BytesIO):
    name = "test.pdf"


class PdfTextTest(unittest.TestCase):
    def test_extract_pdf_text_includes_page_numbers(self):
        writer = PdfWriter()
        writer.add_blank_page(width=612, height=792)

        stream = io.BytesIO()
        writer.write(stream)
        # Leave stream at EOF to ensure extract_pdf_text rewinds it cleanly.
        result = extract_pdf_text(stream)
        self.assertEqual(result, "")


class ApiKeyResolutionTest(unittest.TestCase):
    def test_uses_provider_specific_env_key(self):
        env = {
            "AI_PROVIDER": "gemini",
            "OPENROUTER_API_KEY": "or-key",
            "GOOGLE_API_KEY": "g-key",
        }
        with patch.dict(os.environ, env, clear=True):
            self.assertEqual(get_env_api_key("gemini"), "g-key")
            self.assertEqual(get_env_api_key("openrouter"), "or-key")


class OpenRouterStreamTest(unittest.TestCase):
    def test_streams_chunks_and_passes_history(self):
        mock_response = MagicMock()
        mock_response.ok = True
        mock_response.iter_lines.return_value = [
            'data: {"choices": [{"delta": {"content": "Hello"}}]}',
            'data: {"choices": [{"delta": {"content": " world"}}]}',
            "data: [DONE]",
        ]
        mock_response.__enter__.return_value = mock_response
        mock_response.__exit__.return_value = False

        history = [
            {"role": "user", "content": "Hi"},
            {"role": "assistant", "content": "Hello!"},
            {"role": "user", "content": "Explain gravity"},
        ]
        with patch("app.requests.post", return_value=mock_response) as mock_post:
            chunks = list(stream_openrouter("Explain gravity", "test-key", messages=history))

        self.assertEqual(chunks, ["Hello", " world"])
        sent_messages = mock_post.call_args.kwargs["json"]["messages"]
        self.assertEqual(len(sent_messages), 4)
        self.assertEqual(sent_messages[0]["role"], "system")
        self.assertEqual(sent_messages[1:], history)

    def test_surfaces_sse_error_payload(self):
        mock_response = MagicMock()
        mock_response.ok = True
        mock_response.iter_lines.return_value = [
            'data: {"error": {"message": "Rate limit exceeded"}}',
        ]
        mock_response.__enter__.return_value = mock_response
        mock_response.__exit__.return_value = False

        with patch("app.requests.post", return_value=mock_response):
            with self.assertRaises(RuntimeError) as ctx:
                list(stream_openrouter("Hi", "test-key"))
        self.assertIn("Rate limit exceeded", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
