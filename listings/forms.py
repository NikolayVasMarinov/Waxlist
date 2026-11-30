from django import forms

from listings.models import Listing


class ListingCreateForm(forms.ModelForm):
    class Meta:
        model = Listing
        exclude = ["created_at", "updated_at", "favourited_by", "seller"]

    def clean_genres(self):
        genres = self.cleaned_data.get("genres")
        if not genres:
            raise forms.ValidationError("Vinyl must have at least one Genre.")
        return genres