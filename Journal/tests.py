from datetime import date

from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import Category, JournalEntry, ContactMessage

from io import BytesIO
from tempfile import TemporaryDirectory
from PIL import Image

from django.test import override_settings
from django.core.files.uploadedfile import SimpleUploadedFile

User = get_user_model()


class JournalTests(TestCase):

    @classmethod
    def setUpTestData(cls):

        cls.user1 = User.objects.create_user(username='user1')
        cls.user2 = User.objects.create_user(username='user2')

        cls.category = Category.objects.create(
            Category_name='Travel',
            owner=cls.user1
        )

        cls.entry = JournalEntry.objects.create(
            title='Private memory',
            description='My personal travel journal.',
            category=cls.category,
            owner=cls.user1,
            date=date(2026, 12, 25)
        )

    def test_login_required(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 302)

    def test_owner_can_view_entry(self):
        self.client.force_login(self.user1)

        response = self.client.get(
            reverse('entry_detail', args=[self.entry.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Private memory')

    def test_other_user_cannot_view_entry(self):
        self.client.force_login(self.user2)

        response = self.client.get(
            reverse('entry_detail', args=[self.entry.pk])
        )

        self.assertEqual(response.status_code, 404)

    def test_other_user_cannot_delete_entry(self):
        self.client.force_login(self.user2)

        response = self.client.post(
            reverse('delete_entry', args=[self.entry.pk])
        )

        self.assertEqual(response.status_code, 404)

        self.assertTrue(
            JournalEntry.objects.filter(pk=self.entry.pk).exists()
        )

    def test_duplicate_category(self):
        self.client.force_login(self.user1)

        self.client.post(
            reverse('manage_categories'),
            {'Category_name': 'travel'}
        )

        self.assertEqual(
            Category.objects.filter(
                owner=self.user1,
                Category_name__iexact='travel'
            ).count(),
            1
        )
    
    def test_other_user_cannot_edit_entry(self):
        self.client.force_login(self.user2)

        response = self.client.post(
            reverse('edit_entry', args=[self.entry.pk])
        )

        self.assertEqual(response.status_code, 404)

    def test_other_user_cannot_use_category(self):
        self.client.force_login(self.user2)

        response = self.client.post(
            reverse('create_entry'),
            {
                'title': 'Test memory',
                'description': 'Test description',
                'category': self.category.pk,
                'date': '2026-12-25'
            }
        )

        self.assertEqual(response.status_code, 200)

        self.assertIn('category', response.context['form'].errors)

        self.assertFalse(
            JournalEntry.objects.filter(owner=self.user2).exists()
        )

    def test_category_deletion_requires_confirmation(self):
        self.client.force_login(self.user1)

        self.client.post(
            reverse('delete_category', args=[self.category.pk])
        )

        self.assertTrue(
            Category.objects.filter(pk=self.category.pk).exists()
        )

        self.assertTrue(
            JournalEntry.objects.filter(pk=self.entry.pk).exists()
        )

    def test_confirmed_category_deletion(self):
        self.client.force_login(self.user1)

        response = self.client.post(
            reverse('delete_category', args=[self.category.pk]),
            {'confirm_delete': 'yes'}
        )

        self.assertEqual(response.status_code, 302)

        self.assertFalse(
            Category.objects.filter(pk=self.category.pk).exists()
        )

        self.assertFalse(
            JournalEntry.objects.filter(pk=self.entry.pk).exists()
        )

    def test_contact_form(self):

        response = self.client.post(
            reverse('contact'),
            {
                'name': 'Test User',
                'email': 'test@example.com',
                'subject': 'Test subject',
                'message': 'Testing the contact functionality.'
            }
        )

        self.assertEqual(response.status_code, 302)

        self.assertTrue(
            ContactMessage.objects.filter(
                subject='Test subject'
            ).exists()
        )


class PhotoTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(username='photo_owner')
        cls.other_user = User.objects.create_user(username='other_user')

        cls.category = Category.objects.create(
            Category_name='Photography',
            owner=cls.user
        )

    def setUp(self):
        media_folder = TemporaryDirectory()
        self.addCleanup(media_folder.cleanup)

        settings = override_settings(MEDIA_ROOT=media_folder.name)
        settings.enable()
        self.addCleanup(settings.disable)

        self.client.force_login(self.user)

    def make_photo(self, name):
        buffer = BytesIO()

        Image.new('RGB', (10, 10), 'green').save(
            buffer, format='PNG'
        )

        return SimpleUploadedFile(
            name,
            buffer.getvalue(),
            content_type='image/png'
        )

    def create_photo_entry(self):
        response = self.client.post(
            reverse('create_entry'),
            {
                'title': 'Photo test',
                'description': 'Testing photo uploads.',
                'photo': self.make_photo('test.png'),
                'category': self.category.pk,
                'date': '2026-12-25'
            }
        )

        self.assertEqual(response.status_code, 302)

        return JournalEntry.objects.get(
            title='Photo test',
            owner=self.user
        )

    def test_photo_upload_and_privacy(self):
        entry = self.create_photo_entry()

        self.assertTrue(
            entry.photo.storage.exists(entry.photo.name)
        )

        response = self.client.get(
            reverse('view_photo', args=[entry.pk])
        )

        self.assertEqual(response.status_code, 200)
        response.close()

        self.client.force_login(self.other_user)

        response = self.client.get(
            reverse('view_photo', args=[entry.pk])
        )

        self.assertEqual(response.status_code, 404)

    def test_photo_replacement(self):
        entry = self.create_photo_entry()
        old_photo = entry.photo.name

        with self.captureOnCommitCallbacks(execute=True):

            response = self.client.post(
                reverse('edit_entry', args=[entry.pk]),
                {
                    'title': 'Photo test',
                    'description': 'Updated description.',
                    'photo': self.make_photo('replacement.png'),
                    'category': self.category.pk,
                    'date': '2026-12-25'
                }
            )

        self.assertEqual(response.status_code, 302)

        entry.refresh_from_db()

        self.assertFalse(entry.photo.storage.exists(old_photo))
        self.assertTrue(entry.photo.storage.exists(entry.photo.name))

    def test_photo_deletion(self):
        entry = self.create_photo_entry()

        photo_name = entry.photo.name
        storage = entry.photo.storage

        with self.captureOnCommitCallbacks(execute=True):

            response = self.client.post(
                reverse('delete_entry', args=[entry.pk])
            )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(storage.exists(photo_name))