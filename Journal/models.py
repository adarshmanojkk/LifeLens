from django.db import models
from django.conf import settings
from django.db.models.functions import Lower

class Category(models.Model):

    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT
    )

    Category_name = models.CharField(max_length=50)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                Lower('Category_name'),
                'owner',
                name='unique_category_per_owner'
            )
        ]

    def __str__(self):
        return self.Category_name

class JournalEntry(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    title = models.CharField(max_length=200)
    description = models.TextField()
    photo = models.ImageField(upload_to='journal_photos/', blank=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT)
    location = models.CharField(max_length=50, blank=True)
    date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
    
class ContactMessage(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=150)
    message = models.TextField(max_length=3000)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.subject