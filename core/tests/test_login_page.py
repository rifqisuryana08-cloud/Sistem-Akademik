from django.test import TestCase, Client

class LoginPageTest(TestCase):
    def test_login_page_renders(self):
        c = Client()
        resp = c.get('/accounts/login/')
        self.assertEqual(resp.status_code, 200)
        self.assertIn('Login', resp.content.decode())
