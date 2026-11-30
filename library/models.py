from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator, RegexValidator
from django.db import models
from django.utils.text import slugify

isbn_validator = RegexValidator(
    regex=r"^(?:\d{9}[\dXx]|\d{13})$",
    message="Enter a valid ISBN-10 (10 characters) or ISBN-13 (13 digits), without spaces or hyphens."
)

class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    bio = models.CharField(max_length=240, blank=True)
    housing_block = models.CharField(max_length=80, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username}'s profile"

class Book(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "available", "Available"
        RESERVED = "reserved", "Reserved"
        BORROWED = "borrowed", "Borrowed"

    class ExchangeType(models.TextChoices):
        LEND = "lend", "Lend"
        SWAP = "swap", "Swap"
        BOTH = "both", "Lend or swap"

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="books")
    title = models.CharField(max_length=180)
    author = models.CharField(max_length=140)
    isbn = models.CharField(max_length=13, blank=True, validators=[isbn_validator])
    subject = models.CharField(max_length=80, default="General")
    edition = models.PositiveSmallIntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(99)])
    copies = models.PositiveSmallIntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(50)])
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.AVAILABLE)
    exchange_type = models.CharField(max_length=8, choices=ExchangeType.choices, default=ExchangeType.BOTH)
    description = models.TextField(max_length=1200, blank=True)
    cover_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(condition=models.Q(edition__gte=1) & models.Q(edition__lte=99), name="edition_range"),
            models.CheckConstraint(condition=models.Q(copies__gte=1) & models.Q(copies__lte=50), name="copies_range"),
        ]

    def __str__(self):
        return f"{self.title} — {self.author}"

    @property
    def status_label(self):
        return self.get_status_display()

class BorrowRequest(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        DECLINED = "declined", "Declined"
        RETURNED = "returned", "Returned"

    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="requests")
    requester = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="borrow_requests")
    message = models.CharField(max_length=500)
    requested_action = models.CharField(max_length=10, choices=[("borrow", "Borrow"), ("swap", "Swap")], default="borrow")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [models.UniqueConstraint(fields=["book", "requester"], name="one_request_per_book_user")]

    def __str__(self):
        return f"{self.requester} → {self.book}"
