import io
import unittest

from app import create_app


class FlaskAppTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()

    def test_health_endpoint(self):
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        self.assertIn('status', response.get_json())

    def test_analyze_requires_resume_text(self):
        response = self.client.post('/analyze', json={})
        self.assertEqual(response.status_code, 400)
        self.assertIn('No resume text provided', response.get_json()['message'])

    def test_upload_rejects_invalid_pdf_file(self):
        response = self.client.post(
            '/upload',
            data={'file': (io.BytesIO(b'not a real pdf'), 'resume.pdf')},
            content_type='multipart/form-data'
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('readable PDF', response.get_json()['message'])


if __name__ == "__main__":
    unittest.main()
