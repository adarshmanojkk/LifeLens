from django.shortcuts import render, redirect, get_object_or_404
from .models import Category, JournalEntry
from .forms import JournalEntryForm, CategoryForm, ContactForm
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.contrib import messages
from django.db.models import ProtectedError, Q
from django.db import transaction

@login_required
def home(request):

    entry = JournalEntry.objects.filter(
        owner=request.user
    ).select_related('category')

    categories = Category.objects.filter(owner=request.user)

    category_id = request.GET.get('category')
    query = request.GET.get('q', '').strip()
    sort = request.GET.get('sort', 'newest')

    selected_category = None

    if category_id:
        try:
            category_id = int(category_id)

            if 0 < category_id <= 9223372036854775807:
                if categories.filter(pk=category_id).exists():
                    selected_category = category_id
                    entry = entry.filter(category_id=category_id)

        except ValueError:
            pass

    if query:
        entry = entry.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(location__icontains=query)
        )

    if sort == 'oldest':
        entry = entry.order_by('date', 'pk')
    else:
        sort = 'newest'
        entry = entry.order_by('-date', '-pk')

    return render(request, 'journal/home.html', {
        'entry': entry,
        'categories': categories,
        'selected_category': selected_category,
        'query': query,
        'sort': sort
    })


@login_required
def create_entry(request):
    if request.method == 'POST':
        form = JournalEntryForm(
            request.POST,
            request.FILES,
            user=request.user
        )

        if form.is_valid():
            entry = form.save(commit=False)
            entry.owner = request.user
            entry.save()
            return redirect('home')

    else:
        form = JournalEntryForm(user=request.user)

    return render(request, 'journal/create_entry.html', {
        'form': form
    })


@login_required
def edit_entry(request, pk):
    entry = get_object_or_404(
        JournalEntry, pk=pk, owner=request.user
    )

    if request.method == 'POST':
        form = JournalEntryForm(
            request.POST,
            request.FILES,
            instance=entry,
            user=request.user
        )

        if form.is_valid():
            form.save()
            return redirect('home')

    else:
        form = JournalEntryForm(
            instance=entry,
            user=request.user
        )

    return render(request, 'journal/edit_entry.html', {
        'form': form,
        'item': entry,
    })


@login_required
def delete_entry(request, pk):
    entry = get_object_or_404(
        JournalEntry, pk=pk, owner=request.user
    )

    if request.method == 'POST':
        entry.delete()
        return redirect('home')

    return render(request, 'journal/delete_entry.html', {
        'entry': entry
    })


@login_required
def view_photo(request, pk):
    entry = get_object_or_404(
        JournalEntry, pk=pk, owner=request.user
    )

    if not entry.photo:
        raise Http404()

    try:
        response = FileResponse(entry.photo.open('rb'))
    except FileNotFoundError:
        raise Http404()

    response['Cache-Control'] = 'private, no-store'
    return response

def landing(request):
    samples = [
        {
            'title': 'Weekend escape',
            'category': 'Travel',
            'photo': 'images/travel.jpg',
        },
        {
            'title': 'Dinner diaries',
            'category': 'Food',
            'photo': 'images/food.jpg',
        },
        {
            'title': 'Slow mornings',
            'category': 'Drinks',
            'photo': 'images/coffee.jpg',
        },
        {
            'title': 'Favourite people',
            'category': 'People',
            'photo': 'images/people.jpg',
        },
    ]

    return render(request, 'journal/landing.html', {
        'samples': samples
    })

@login_required
def entry_detail(request, pk):
    entry = get_object_or_404(
        JournalEntry, pk=pk, owner=request.user
    )

    return render(request, 'journal/entry_detail.html', {
        'entry': entry
    })

def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request, 'Your message has been received!'
            )

            return redirect('contact')

    else:
        form = ContactForm()

    return render(request, 'journal/contact.html', {
        'form': form
    })

@login_required
def manage_categories(request):
    categories = Category.objects.filter(owner=request.user)

    if request.method == 'POST':
        form = CategoryForm(request.POST, user=request.user)

        if form.is_valid():
            category = form.save(commit=False)
            category.owner = request.user
            category.save()

            messages.success(request, 'Category created successfully!')
            return redirect('manage_categories')

    else:
        form = CategoryForm(user=request.user)

    return render(request, 'journal/manage_categories.html', {
        'categories': categories,
        'form': form
    })

@login_required
def edit_category(request, pk):
    category = get_object_or_404(
        Category, pk=pk, owner=request.user
    )

    if request.method == 'POST':
        form = CategoryForm(
            request.POST,
            instance=category,
            user=request.user
        )

        if form.is_valid():
            form.save()

            messages.success(request, 'Category updated successfully!')
            return redirect('manage_categories')

    else:
        form = CategoryForm(
            instance=category,
            user=request.user
        )

    return render(request, 'journal/edit_category.html', {
        'form': form,
        'category': category
    })

@login_required
def delete_category(request, pk):

    category = get_object_or_404(
        Category, pk=pk, owner=request.user
    )

    entries = JournalEntry.objects.filter(
        category=category,
        owner=request.user
    )

    entry_count = entries.count()

    has_other_entries = JournalEntry.objects.filter(
        category=category
    ).exclude(owner=request.user).exists()

    error = None

    if request.method == 'POST':

        confirmed = request.POST.get('confirm_delete') == 'yes'

        if has_other_entries:
            error = 'This category cannot be deleted.'

        elif entry_count > 0 and not confirmed:
            error = 'Please confirm the deletion.'

        else:
            try:
                with transaction.atomic():

                    if confirmed:
                        entries.delete()

                    category.delete()

            except ProtectedError:
                error = 'The category still contains protected entries.'

            else:
                messages.success(
                    request, 'Category deleted successfully!'
                )
                return redirect('manage_categories')

    return render(request, 'journal/delete_category.html', {
        'category': category,
        'entry_count': entry_count,
        'has_other_entries': has_other_entries,
        'error': error
    })