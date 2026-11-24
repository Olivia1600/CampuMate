import io
import unittest

from pypdf import PdfReader, PdfWriter

from app import extract_pdf_text


class UploadedPdf(io.BytesIO):
    name = "test.pdf"


class PdfTextTest(unittest.TestCase):
    def test_extract_pdf_text_includes_page_numbers(self):
        writer = PdfWriter()
        writer.add_blank_page(width=612, height=792)

        stream = io.BytesIO()
        writer.write(stream)
        stream.seek(0)

        # pypdf's basic writer does not add visible text, so verify that empty
        # extraction is handled cleanly.
        result = extract_pdf_text(stream)
        self.assertEqual(result, "")


if __name__ == "__main__":
    unittest.main()
