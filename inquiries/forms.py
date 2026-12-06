import random
from django import forms

from inquiries.models import Inquiry


class InquiryForm(forms.ModelForm):
    class Meta:
        model = Inquiry
        fields = ["message"]
        widgets = {
            "message": forms.Textarea(attrs={"rows": 5, "maxlength": 250}),
        }
        labels = {
            "message": "Message"
        }
        error_messages = {
            "message": {
                "max_length": "Message limit reached!"
            }
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        placeholders = [
            "I'd love to give this record a new home...",
            "Any pops, clicks or skips I should know about?",
            "Could you share a few more pictures?",
            "How do you usually package your records?",
            "Would you be open to a different offer?",
            "I think my turntable needs this...",
            "This one's been on my wishlist!",
            "Mind telling me more about it?",
            "Let's get this record spinning again.",
            "One more record won't hurt, right?",
            "Could we arrange a purchase?",
            "How does the record sound?",
            "A new addition to my collection, perhaps?"
        ]
        self.fields["message"].widget.attrs["placeholder"] = random.choice(placeholders)

