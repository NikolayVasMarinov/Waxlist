from decimal import Decimal

from django import forms
from django.core.validators import MinValueValidator

from catalog.models import Genre
from core.validators import validate_year
from listings.models import Listing


class ListingCreateForm(forms.ModelForm):
    class Meta:
        model = Listing
        exclude = ["created_at", "updated_at", "favourited_by", "seller", "status"]
        widgets = {"genres": forms.CheckboxSelectMultiple}
        labels = {
            "media_condition": "Record condition",
            "sleeve_condition": "Sleeve condition",
        }
        help_texts = {
            "cover": "Upload a cover image up to 2 MB.",
            "release_year": "Enter the original release year.",
            "catalogue_number": "Catalogue number printed on the record or sleeve.",
            "genres": "Select one or more genres.",
        }
        error_messages = {
            "price": {
                "min_value": "Can't be zero or negative."
            }
        }

    def clean_genres(self):
        genres = self.cleaned_data.get("genres")
        if not genres:
            raise forms.ValidationError("Vinyl must have at least one Genre.")
        return genres

class ListingUpdateForm(ListingCreateForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["artist"].disabled = True

    class Meta(ListingCreateForm.Meta):
        exclude = ["created_at", "updated_at", "favourited_by", "seller"]

class ListingFilterForm(forms.Form):
    title = forms.CharField(
        required=False,
        max_length=150,
        label="Title",
        widget=forms.TextInput(attrs={"placeholder": "Search by title"}),
        error_messages={"max_length": "Title must not exceed 150 characters."},
    )
    artist = forms.CharField(
        required=False,
        max_length=100,
        label="Artist name",
        widget=forms.TextInput(attrs={"placeholder": "Search by artist name"}),
        error_messages={"max_length": "Artist name must not exceed 100 characters."},
    )
    label = forms.CharField(
        required=False,
        max_length=100,
        label="Record label",
        widget=forms.TextInput(attrs={"placeholder": "Search by record label name"}),
        error_messages={"max_length": "Record label name must not exceed 100 characters."},
    )
    genres = forms.ModelMultipleChoiceField(
        queryset=Genre.objects.all(),
        label="Genres",
        widget=forms.CheckboxSelectMultiple,
        required=False,
        error_messages={"invalid_choice": "Select a valid genre/s."},
        help_text="Select one or more genres. Leave unchecked for all genres.",
    )
    release_year_from = forms.IntegerField(
        required=False,
        label="Year from",
        widget=forms.NumberInput(attrs={"placeholder": "e.g. 1990"}),
        validators=[validate_year],
        error_messages={"invalid": "Enter a valid year."},
    )
    release_year_to = forms.IntegerField(
        required=False,
        label="Year to",
        widget=forms.NumberInput(attrs={"placeholder": "e.g. 2023"}),
        validators=[validate_year],
        error_messages={"invalid": "Enter a valid year."},
    )
    min_price = forms.DecimalField(
        required=False,
        label="Minimum price",
        widget=forms.NumberInput(attrs={
            "placeholder": "e.g. 30",
            "decimal_places": 2,
            "max_digits": 8
        }),
        validators=[MinValueValidator(Decimal('0.01'))],
        error_messages={"min_value": "Minimum price must be greater than or equal to 0.01"},
    )
    max_price = forms.DecimalField(
        required=False,
        label="Maximum price",
        widget=forms.NumberInput(attrs={
            "placeholder": "e.g. 100",
            "decimal_places": 2,
            "max_digits": 8
        }),
        validators=[MinValueValidator(Decimal('0.01'))],
        error_messages={"min_value": "Maximum price must be greater than or equal to 0.01"},
    )
    condition = forms.ChoiceField(
        choices=Listing.ConditionChoices,
        required=False,
        label="Media or sleeve condition",
        widget=forms.Select,
        error_messages={"invalid_choice": "Select a valid condition."},
        help_text="Matches the record or sleeve condition.",
    )

    sort = forms.ChoiceField(
        required=False,
        label="Sort by",
        choices=[
            ("", "Default order"),
            ("newest", "Newest first"),
            ("oldest", "Oldest first"),
            ("title", "Title A–Z"),
            ("favourite_count", "Most popular"),
            ("best_condition", "Best condition"),
            ("cheapest", "Lowest price"),
            ("priciest", "Highest price"),
        ],
        error_messages={
            "invalid_choice": "Select a valid sorting option.",
        },
    )

    def clean(self):
        cleaned_data = super().clean()
        min_price = cleaned_data.get("min_price")
        max_price = cleaned_data.get("max_price")
        year_from = cleaned_data.get("release_year_from")
        year_to = cleaned_data.get("release_year_to")

        if min_price and max_price and min_price > max_price:
            raise forms.ValidationError("Minimum price must be less than or equal to maximum price.")

        if year_from and year_to and year_from > year_to:
            raise forms.ValidationError("Release year from must be less than or equal to release year to.")

        return cleaned_data