from django.contrib import admin
from .models import Book, Profile, BorrowRequest

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "owner", "subject", "status", "exchange_type", "created_at")
    list_filter = ("status", "subject", "exchange_type")
    search_fields = ("title", "author", "isbn", "owner__username")

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "housing_block", "created_at")

@admin.register(BorrowRequest)
class BorrowRequestAdmin(admin.ModelAdmin):
    list_display = ("book", "requester", "status", "created_at")
    list_filter = ("status",)
