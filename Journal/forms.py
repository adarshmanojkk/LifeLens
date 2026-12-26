from django import forms
from .models import JournalEntry, Category, ContactMessage

class JournalEntryForm(forms.ModelForm):

    class Meta:
        model = JournalEntry
        fields = ['title', 'description', 'photo',
                  'category', 'location', 'date']

        widgets = {
            'date': forms.DateInput(
                format='%Y-%m-%d',
                attrs={'type': 'date'}
            ),
            'photo': forms.FileInput(),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['category'].queryset = Category.objects.none()

        if user is not None:
            self.fields['category'].queryset = (
                Category.objects.filter(owner=user)
            )

class CategoryForm(forms.ModelForm):

    class Meta:
        model = Category
        fields = ['Category_name']

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_Category_name(self):
        name = self.cleaned_data['Category_name'].strip()

        if self.user is not None:

            categories = Category.objects.filter(
                owner=self.user,
                Category_name__iexact=name
            )

            if self.instance.pk:
                categories = categories.exclude(pk=self.instance.pk)

            if categories.exists():
                raise forms.ValidationError(
                    'This category already exists.'
                )

        return name

class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'subject', 'message']

        widgets = {
            'message': forms.Textarea(attrs={'rows': 4}),
        }