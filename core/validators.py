from datetime import datetime
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db.models.fields.files import FieldFile
from django.utils.text import slugify
from django.core.files.uploadedfile import UploadedFile


def validate_year(year: int):
    if year < 1948:
        raise ValidationError(f"Vinyl must be from the LP era (after 1948)")
    if year > datetime.now().year:
        raise ValidationError(f"Vinyl can't be from the future")

def validate_file_size(file):
    if isinstance(file, UploadedFile) or (isinstance(file, FieldFile) and not file._committed):
        if file.size > 2 * 1024 * 1024:
            raise ValidationError("File size must be less than 2MB")

def validate_image_extension(file):
    if isinstance(file, UploadedFile) or (isinstance(file, FieldFile) and not file._committed):
        FileExtensionValidator(
            allowed_extensions=["jpg", "jpeg", "png", "webp"],
            message="Image must have a JPG, JPEG, PNG, or WEBP extension",
        )(file)


def validate_slug(name, model, pk=None):
    candidate_slug = slugify(name)

    if not candidate_slug:
        raise ValidationError({
            "name": "Please use at least one Latin letter or digit.",
        })

    duplicates = model.objects.filter(slug=candidate_slug)

    if pk is not None:
        duplicates = duplicates.exclude(pk=pk)

    if duplicates.exists():
        raise ValidationError({
            "name": f"{model.__name__} with this generated URL already exists.",
        })