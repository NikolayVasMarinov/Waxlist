from django import forms

from catalog.models import Artist


class ArtistForm(forms.ModelForm):
    class Meta:
        model = Artist
        fields = ["name", "country", "bio"]
        labels = {
            "bio": "Artist's biography"
        }
        error_messages = {
            "name": {
                "unique": "This artist already exists."
            }
        }