from django.test import TestCase, Client
from unittest.mock import patch
from django.core.files.uploadedfile import SimpleUploadedFile
from .engine import getChat, contextual_chat

class ChatTests(TestCase):
    def test_engine(self):
        self.assertIn('Welcome',getChat('hi'))
        self.assertIn('Soil',getChat('rice soil'))
        self.assertIn('Late Blight',getChat('tomato late blight'))
        self.assertIn('specify',getChat('early blight'))
    def test_context(self):
        c={}; contextual_chat('rice soil',c)
        self.assertIn('Rice',contextual_chat('what about rainfall',c))
    def test_session(self):
        self.client.post('/ChatData',{'mytext':'rice soil'})
        self.assertContains(self.client.post('/ChatData',{'mytext':'yield'}),'Rice')
        self.assertNotContains(Client().post('/ChatData',{'mytext':'yield'}),'Average yield for Rice')
        self.client.post('/reset')
        self.assertNotContains(self.client.post('/ChatData',{'mytext':'yield'}),'Average yield for Rice')
    def test_pages(self):
        for path in ('/','/Upload.html','/Record'):
            self.assertEqual(self.client.get(path).status_code,200)
    @patch('ChatBotApp.views.predict_image',return_value=(18,.9))
    def test_upload(self,mock):
        self.assertContains(self.client.post('/UploadAction',{'t1':SimpleUploadedFile('leaf.jpg',b'test')}),'Late Blight')
