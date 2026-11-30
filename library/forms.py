from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .models import Book, BorrowRequest, Profile

class SignUpForm(UserCreationForm):
    first_name = forms.CharField(max_length=80, required=True)
    email = forms.EmailField(required=True)
    class Meta:
        model = User
        fields = ("username", "first_name", "email", "password1", "password2")

class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ("title", "author", "isbn", "subject", "edition", "copies", "status", "exchange_type", "description", "cover_url")
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}

    def clean_title(self):
        value = self.cleaned_data["title"].strip()
        if not value:
            raise ValidationError("Book title cannot be empty.")
        return value

    def clean_author(self):
        value = self.cleaned_data["author"].strip()
        if not value:
            raise ValidationError("Author cannot be empty.")
        return value

    def clean_isbn(self):
        value = self.cleaned_data.get("isbn", "").replace("-", "").replace(" ", "")
        if value:
            if len(value) == 10:
                valid = value[:9].isdigit() and (value[9].isdigit() or value[9].upper() == "X")
            else:
                valid = len(value) == 13 and value.isdigit()
            if not valid:
                raise ValidationError("Enter a valid ISBN-10 or ISBN-13.")
        return value

class BorrowRequestForm(forms.ModelForm):
    class Meta:
        model = BorrowRequest
        fields = ("requested_action", "message")
        widgets = {"message": forms.Textarea(attrs={"rows": 3, "placeholder": "Introduce yourself and explain when you can collect/return the book."})}

    def clean_message(self):
        value = self.cleaned_data["message"].strip()
        if len(value) < 10:
            raise ValidationError("Please provide at least 10 characters so the owner has enough context.")
        return value

class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("avatar", "bio", "housing_block")
        widgets = {"bio": forms.Textarea(attrs={"rows": 3})}

    def clean_avatar(self):
        avatar = self.cleaned_data.get("avatar")
        if avatar:
            if avatar.size > 2 * 1024 * 1024:
                raise ValidationError("Avatar must be 2 MB or smaller.")
            ext = avatar.name.rsplit(".", 1)[-1].lower()
            if ext not in {"jpg", "jpeg", "png", "webp"}:
                raise ValidationError("Use a JPG, JPEG, PNG, or WEBP image.")
        return avatar
