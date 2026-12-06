from django import forms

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