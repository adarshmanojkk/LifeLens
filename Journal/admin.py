from django.contrib import admin
from .models import Category, JournalEntry, ContactMessage


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['Category_name', 'owner']
    search_fields = ['Category_name', 'owner__username']
    list_filter = ['owner']


@admin.register(JournalEntry)
class JournalEntryAdmin(admin.ModelAdmin):
    list_display = ['title', 'owner', 'category', 'location', 'date']
    search_fields = ['title', 'description', 'location', 'owner__username']
    list_filter = ['category', 'date', 'owner']
    ordering = ['-date']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['subject', 'name', 'email', 'created_at']
    search_fields = ['subject', 'name', 'email']
    list_filter = ['created_at']
    ordering = ['-created_at']
    readonly_fields = ['created_at']