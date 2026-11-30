from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import IntegrityError
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .forms import SignUpForm, BookForm, BorrowRequestForm, ProfileForm
from .models import Book, BorrowRequest, Profile

def home(request):
    featured = Book.objects.filter(status=Book.Status.AVAILABLE).select_related("owner")[:6]
    stats = {"books": Book.objects.count(), "members": Profile.objects.count(), "requests": BorrowRequest.objects.count()}
    return render(request, "library/home.html", {"featured": featured, "stats": stats})

def catalog(request):
    qs = Book.objects.select_related("owner").all()
    query = request.GET.get("q", "").strip()
    subject = request.GET.get("subject", "").strip()
    status = request.GET.get("status", "").strip()
    if query:
        qs = qs.filter(Q(title__icontains=query) | Q(author__icontains=query) | Q(subject__icontains=query) | Q(isbn__icontains=query))
    if subject:
        qs = qs.filter(subject__iexact=subject)
    if status in dict(Book.Status.choices):
        qs = qs.filter(status=status)
    paginator = Paginator(qs, 9)
    page_obj = paginator.get_page(request.GET.get("page"))
    subjects = Book.objects.order_by("subject").values_list("subject", flat=True).distinct()
    return render(request, "library/catalog.html", {"page_obj": page_obj, "books": page_obj.object_list, "query": query, "subject": subject, "status": status, "subjects": subjects})

def book_detail(request, pk):
    book = get_object_or_404(Book.objects.select_related("owner"), pk=pk)
    form = BorrowRequestForm()
    return render(request, "library/book_detail.html", {"book": book, "form": form})

@login_required
def book_create(request):
    if request.method == "POST":
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save(commit=False)
            book.owner = request.user
            book.save()
            messages.success(request, "Your book is now listed in the library.")
            return redirect("book_detail", pk=book.pk)
    else:
        form = BookForm()
    return render(request, "library/book_form.html", {"form": form, "heading": "Add a book", "button": "Publish listing"})

@login_required
def book_update(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.owner_id != request.user.id and not request.user.is_staff:
        messages.error(request, "Only the listing owner can edit this book.")
        return redirect("book_detail", pk=book.pk)
    if request.method == "POST":
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            messages.success(request, "Listing updated.")
            return redirect("book_detail", pk=book.pk)
    else:
        form = BookForm(instance=book)
    return render(request, "library/book_form.html", {"form": form, "heading": "Edit listing", "button": "Save changes", "book": book})

@login_required
@require_POST
def book_delete(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.owner_id != request.user.id and not request.user.is_staff:
        messages.error(request, "Only the listing owner can delete this book.")
        return redirect("book_detail", pk=book.pk)
    book.delete()
    messages.success(request, "Listing deleted.")
    return redirect("catalog")

@login_required
def request_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if book.owner_id == request.user.id:
        messages.error(request, "You cannot request your own listing.")
        return redirect("book_detail", pk=pk)
    if book.status != Book.Status.AVAILABLE:
        messages.error(request, "This listing is not currently available.")
        return redirect("book_detail", pk=pk)
    if request.method == "POST":
        form = BorrowRequestForm(request.POST)
        if form.is_valid():
            try:
                item = form.save(commit=False)
                item.book = book
                item.requester = request.user
                item.save()
                messages.success(request, "Your request has been sent to the book owner.")
                return redirect("my_requests")
            except IntegrityError:
                form.add_error(None, "You already have a request for this book.")
    else:
        form = BorrowRequestForm()
    return render(request, "library/request_form.html", {"book": book, "form": form})

@login_required
def my_requests(request):
    incoming = BorrowRequest.objects.filter(book__owner=request.user).select_related("book", "requester")
    outgoing = BorrowRequest.objects.filter(requester=request.user).select_related("book", "book__owner")
    return render(request, "library/my_requests.html", {"incoming": incoming, "outgoing": outgoing})

@login_required
@require_POST
def update_request_status(request, pk, status):
    item = get_object_or_404(BorrowRequest.objects.select_related("book"), pk=pk)
    if item.book.owner_id != request.user.id and not request.user.is_staff:
        messages.error(request, "Only the book owner can update this request.")
        return redirect("my_requests")
    if status not in {BorrowRequest.Status.APPROVED, BorrowRequest.Status.DECLINED, BorrowRequest.Status.RETURNED}:
        messages.error(request, "Invalid request status.")
        return redirect("my_requests")
    item.status = status
    item.save(update_fields=["status"])
    if status == BorrowRequest.Status.APPROVED:
        item.book.status = Book.Status.BORROWED
        item.book.save(update_fields=["status", "updated_at"])
    elif status == BorrowRequest.Status.RETURNED:
        item.book.status = Book.Status.AVAILABLE
        item.book.save(update_fields=["status", "updated_at"])
    messages.success(request, "Request status updated.")
    return redirect("my_requests")

def signup(request):
    if request.user.is_authenticated:
        return redirect("catalog")
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            Profile.objects.get_or_create(user=user)
            login(request, user)
            messages.success(request, f"Welcome to the library, {user.first_name or user.username}.")
            return redirect("catalog")
    else:
        form = SignUpForm()
    return render(request, "registration/signup.html", {"form": form})

@login_required
def profile(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated.")
            return redirect("profile")
    else:
        form = ProfileForm(instance=profile)
    return render(request, "library/profile.html", {"form": form, "profile": profile})
