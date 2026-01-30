from django import forms
from django.contrib.auth.forms import (
    UserCreationForm,
    AuthenticationForm,
    PasswordChangeForm as DjangoPasswordChangeForm,
)
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from .models import Profile
import re

class CustomUserCreationForm(UserCreationForm):
    """
    User signup with email, optional names, newsletter opt-in, and terms checkbox.
    """
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={"class": "form-control", "placeholder": "Enter email"}),
        help_text=_("A valid email address is required."),
        label=_("Email"),
    )
    first_name = forms.CharField(
        max_length=30,
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "First name"}),
        label=_("First name"),
    )
    last_name = forms.CharField(
        max_length=30,
        required=False,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Last name"}),
        label=_("Last name"),
    )
    newsletter_subscribe = forms.BooleanField(
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
        label=_("Subscribe to newsletter"),
    )
    terms_accepted = forms.BooleanField(
        required=True,
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
        label=_("I agree to the Terms and Privacy Policy"),
        error_messages={"required": _("Please accept the terms to continue.")},
    )

    class Meta:
        model = User
        fields = ("username", "email", "first_name", "last_name", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Style default auth fields
        self.fields["username"].widget.attrs.update(
            {"class": "form-control", "placeholder": "Choose a username", "autocomplete": "username"}
        )
        self.fields["username"].help_text = _(
            "Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only."
        )
        self.fields["password1"].widget.attrs.update(
            {"class": "form-control", "placeholder": "Create a password", "autocomplete": "new-password"}
        )
        # Let Django render configured validators' help text
        # via password_validators_help_text_html in templates if desired
        self.fields["password2"].widget.attrs.update(
            {"class": "form-control", "placeholder": "Confirm password", "autocomplete": "new-password"}
        )

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if email and User.objects.filter(email__iexact=email).exists():
            raise ValidationError(_("An account with this email already exists."))
        return email

    def clean_username(self):
        username = self.cleaned_data.get("username", "")
        if not re.match(r"^[w.@+-]+$", username or ""):
            raise ValidationError(_("Username may contain letters, digits and @/./+/-/_ only."))
        reserved = {
            "admin", "administrator", "root", "system", "support", "help", "contact",
            "about", "login", "logout", "register", "signup", "signin", "api", "www",
        }
        if username.lower() in reserved:
            raise ValidationError(_("This username is reserved, pick another one."))
        return username

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data.get("first_name", "")
        user.last_name = self.cleaned_data.get("last_name", "")
        if commit:
            user.save()
            profile, _ = Profile.objects.get_or_create(user=user)
            profile.newsletter_subscribed = self.cleaned_data.get("newsletter_subscribe", False)
            profile.save()
        return user

class CustomAuthenticationForm(AuthenticationForm):
    """
    Login form that accepts username or email in the same field.
    """
    username = forms.CharField(
        widget=forms.TextInput(
            attrs={"class": "form-control", "placeholder": "Username or Email", "autofocus": True}
        ),
        label=_("Username or Email"),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={"class": "form-control", "placeholder": "Password", "autocomplete": "current-password"}
        ),
        label=_("Password"),
    )
    remember_me = forms.BooleanField(
        required=False,
        initial=False,
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
        label=_("Remember me"),
    )

    def clean_username(self):
        """
        If an email is provided, resolve it to the associated username.
        """
        value = self.cleaned_data.get("username", "")
        if "@" in value:
            try:
                user = User.objects.get(email__iexact=value)
                return user.username
            except User.DoesNotExist:
                pass  # fall through to default validation
        return value

class UserUpdateForm(forms.ModelForm):
    """
    Update basic User fields; username shown as read-only for stability.
    """
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"class": "form-control"}),
        help_text=_("A verification email may be sent when changing this value."),
        label=_("Email"),
    )

    class Meta:
        model = User
        fields = ["username", "email", "first_name", "last_name"]
        widgets = {
            "username": forms.TextInput(attrs={"class": "form-control", "readonly": True}),
            "first_name": forms.TextInput(attrs={"class": "form-control"}),
            "last_name": forms.TextInput(attrs={"class": "form-control"}),
        }

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if email and User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk).exists():
            raise ValidationError(_("Another account is already using this email."))
        return email

class ProfileUpdateForm(forms.ModelForm):
    """
    Update extended Profile, including avatar and social links.
    """
    class Meta:
        model = Profile
        fields = [
            "bio", "location", "birth_date", "avatar", "website",
            "twitter", "linkedin", "github", "newsletter_subscribed",
        ]
        widgets = {
            "bio": forms.Textarea(attrs={"class": "form-control", "rows": 4, "maxlength": 500}),
            "location": forms.TextInput(attrs={"class": "form-control"}),
            "birth_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "avatar": forms.FileInput(attrs={"class": "form-control", "accept": "image/*"}),
            "website": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://..."}),
            "twitter": forms.TextInput(attrs={"class": "form-control", "placeholder": "username without @"}),
            "linkedin": forms.TextInput(attrs={"class": "form-control", "placeholder": "profile username"}),
            "github": forms.TextInput(attrs={"class": "form-control", "placeholder": "username"}),
            "newsletter_subscribed": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
        help_texts = {
            "avatar": _("JPG, PNG, GIF, or WebP up to 2MB."),
        }

    def clean_avatar(self):
        """
        Validate avatar size and type; ImageField already ensures image validity.
        """
        avatar = self.cleaned_data.get("avatar")
        if not avatar:
            return avatar
        # size check (2 MB)
        max_bytes = 2 * 1024 * 1024
        if getattr(avatar, "size", 0) > max_bytes:
            raise ValidationError(_("Image too large; must be <= 2MB."))
        # content type check
        allowed = {"image/jpeg", "image/png", "image/gif", "image/webp"}
        ctype = getattr(avatar, "content_type", None)
        if ctype and ctype not in allowed:
            raise ValidationError(_("Unsupported image type. Use JPG, PNG, GIF, or WebP."))
        return avatar

    def clean_website(self):
        url = self.cleaned_data.get("website") or ""
        if url and not url.startswith(("https://", "https://")):
            url = "https://" + url
        return url

    def clean_twitter(self):
        handle = (self.cleaned_data.get("twitter") or "").lstrip("@")
        if handle and not re.match(r"^[A-Za-z0-9_]{1,15}$", handle):
            raise ValidationError(_("Invalid Twitter username."))
        return handle

    def clean_linkedin(self):
        slug = (self.cleaned_data.get("linkedin") or "").strip()
        slug = slug.replace("https://www.linkedin.com/in/", "").replace("https://linkedin.com/in/", "").strip("/ ")
        if slug and not re.match(r"^[a-zA-Z0-9-]{3,100}$", slug):
            raise ValidationError(_("Invalid LinkedIn profile name."))
        return slug

    def clean_github(self):
        user = (self.cleaned_data.get("github") or "").strip()
        user = user.replace("https://github.com/", "").replace("https://www.github.com/", "").strip("/ ")
        if user and not re.match(r"^[a-zA-Z0-9](?:[a-zA-Z0-9]|-(?=[a-zA-Z0-9])){0,38}$", user):
            raise ValidationError(_("Invalid GitHub username."))
        return user

class CustomPasswordChangeForm(DjangoPasswordChangeForm):
    """
    Styled wrapper around Django's password change form (uses configured validators).
    """
    old_password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control", "placeholder": "Current password"}),
        label=_("Current password"),
    )
    new_password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control", "placeholder": "New password"}),
        label=_("New password"),
        help_text=_("Follow the password rules configured for this site."),
    )
    new_password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control", "placeholder": "Confirm new password"}),
        label=_("Confirm new password"),
    )

class ContactForm(forms.Form):
    """
    General contact form used on the Contact page.
    """
    SUBJECT_CHOICES = [
        ("general", _("General Inquiry")),
        ("technical", _("Technical Support")),
        ("partnership", _("Partnership Opportunity")),
        ("bug", _("Bug Report")),
        ("feature", _("Feature Request")),
        ("other", _("Other")),
    ]
    name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Full name"}),
        label=_("Name"),
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"class": "form-control", "placeholder": "you@example.com"}),
        label=_("Email"),
    )
    subject = forms.ChoiceField(
        choices=SUBJECT_CHOICES,
        widget=forms.Select(attrs={"class": "form-control"}),
        label=_("Subject"),
    )
    message = forms.CharField(
        max_length=2000,
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 6, "placeholder": "Type message..."}),
        label=_("Message"),
    )
    copy_to_sender = forms.BooleanField(
        required=False,
        initial=True,
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
        label=_("Send me a copy"),
    )

    def clean_name(self):
        name = (self.cleaned_data.get("name") or "").strip()
        if len(name) < 2:
            raise ValidationError(_("Name must be at least 2 characters."))
        return name

    def clean_message(self):
        msg = (self.cleaned_data.get("message") or "").strip()
        if len(msg) < 10:
            raise ValidationError(_("Message must be at least 10 characters."))
        return msg

class NewsletterSubscriptionForm(forms.Form):
    """
    Simple newsletter email capture with duplicate check.
    """
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"class": "form-control", "placeholder": "Enter email"}),
        label=_("Email"),
    )

    def clean_email(self):
        from blog.models import Newsletter  # local import to avoid circulars

        email = self.cleaned_data.get("email")
        if email and Newsletter.objects.filter(email__iexact=email, active=True).exists():
            raise ValidationError(_("This email is already subscribed."))
        return email

class PasswordResetRequestForm(forms.Form):
    """
    Minimal request form to start the built-in password reset flow.
    """
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"class": "form-control", "placeholder": "Account email", "autocomplete": "email"}),
        label=_("Email"),
    )

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if email and not User.objects.filter(email__iexact=email, is_active=True).exists():
            raise ValidationError(_("No active account found with this email."))
        return email

class DeleteAccountForm(forms.Form):
    """
    Requires password and explicit confirmation for account deletion.
    """
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control", "placeholder": "Current password"}),
        label=_("Password"),
        help_text=_("Enter the current password to confirm deletion."),
    )
    confirm_deletion = forms.BooleanField(
        required=True,
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
        label=_("I understand this action cannot be undone"),
        error_messages={"required": _("Please confirm that deletion is irreversible.")},
    )
    feedback = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Optional feedback"}),
        label=_("Feedback (optional)"),
    )

    def __init__(self, user, *args, **kwargs):
        self.user = user
        super().__init__(*args, **kwargs)

    def clean_password(self):
        pwd = self.cleaned_data.get("password")
        if pwd and not self.user.check_password(pwd):
            raise ValidationError(_("Incorrect password."))
        return pwd

class ProfileForm(forms.ModelForm):
    """
    Form for profile management
    """
    class Meta:
        model = Profile
        fields = ['bio', 'location', 'birth_date', 'avatar', 'website', 'twitter', 'linkedin', 'github']
        widgets = {
            'bio': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4
            }),
            'location': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'birth_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'avatar': forms.FileInput(attrs={
                'class': 'form-control'
            }),
            'website': forms.URLInput(attrs={
                'class': 'form-control'
            }),
            'twitter': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'linkedin': forms.TextInput(attrs={
                'class': 'form-control'
            }),
            'github': forms.TextInput(attrs={
                'class': 'form-control'
            }),
        }