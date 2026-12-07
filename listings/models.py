from decimal import Decimal

from django.core.validators import MinLengthValidator, MinValueValidator, RegexValidator, MaxLengthValidator, \
    FileExtensionValidator
from django.db import models
from django.db.models import CheckConstraint, Q, ManyToManyField, Count, Case
from django.db.models.expressions import When, Value, Exists, OuterRef
from django.urls import reverse

from core.validators import validate_year, validate_file_size
from django.conf import settings

UserModel = settings.AUTH_USER_MODEL


# Create your models here.
class ListingQuerySet(models.QuerySet):
    def active(self):
        return self.filter(status=self.model.StatusChoices.ACTIVE)

    def visible_to(self, user):
        public = Q(status__in=[self.model.StatusChoices.ACTIVE,
                               self.model.StatusChoices.SOLD])
        if user.is_authenticated:
            return self.filter(public | Q(seller=user))
        return self.filter(public)

    def with_favourite_count(self):
        return self.annotate(favourite_count=Count("favourited_by", distinct=True))

    def with_condition_ranks(self):
        media_rank = Case(
            *[
                When(media_condition=choice, then=Value(rank))
                for rank, choice in enumerate(self.model.ConditionChoices.values)
            ],
            default=Value(999),
            output_field=models.IntegerField()
        )
        sleeve_rank = Case(
            *[
                When(sleeve_condition=choice, then=Value(rank))
                for rank, choice in enumerate(self.model.ConditionChoices.values)
            ],
            default=Value(999),
            output_field=models.IntegerField()
        )

        return self.annotate(media_rank=media_rank, sleeve_rank=sleeve_rank)

    def with_favourite_status(self, user):
        if not user.is_authenticated:
            return self.annotate(is_favourited=Value(False, output_field=models.BooleanField()))

        subquery = self.model.objects.filter(pk=OuterRef("pk"), favourited_by=user)

        return self.annotate(is_favourited=Exists(subquery))

class Listing(models.Model):
    class ConditionChoices(models.TextChoices):
        """Based on the goldmine grading scale"""
        MINT = "M", "Mint (M)"
        NEAR_MINT = "NM", "Near Mint (NM)"
        VERY_GOOD_PLUS = "VG+", "Very Good Plus (VG+)"
        VERY_GOOD = "VG", "Very Good (VG)"
        GOOD = "G", "Good (G)"
        FAIR = "F", "Fair (F)"
        POOR = "P", "Poor (P)"

    class StatusChoices(models.TextChoices):
        ACTIVE = "A", "Active"
        SOLD = "S", "Sold"
        HIDDEN = "H", "Hidden"

    title = models.CharField(
        max_length=150,
        validators=[MinLengthValidator(2)],
        error_messages={
            "min_length": "Title must be at least 2 characters long",
        }
    )
    release_year = models.PositiveSmallIntegerField(
        validators=[validate_year],
    )
    catalogue_number = models.CharField(
        max_length=50,
        validators=[RegexValidator(r"^[\da-zA-Z\.\/\- ]{1,}$")],
        error_messages={
            "invalid": "Catalogue number must contain only "
                       "alphanumeric characters, periods, slashes, hyphens, and spaces",
        },
        blank=True,
    )
    pressing_country = models.CharField(
        max_length=50,
        blank=True,
    )
    media_condition = models.CharField(
        max_length=3,
        choices=ConditionChoices.choices
    )
    sleeve_condition = models.CharField(
        max_length=3,
        choices=ConditionChoices.choices
    )
    price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    description = models.TextField(
        blank=True,
        validators=[MaxLengthValidator(2000)],
    )
    cover = models.ImageField(
        upload_to="covers/",
        validators=[
            FileExtensionValidator(
                allowed_extensions=["jpg", "jpeg", "png", "webp"],
                message="Cover image must have a JPG, JPEG, PNG, or WEBP extension",
            ),
            validate_file_size,
        ],
    )
    status = models.CharField(
        max_length=10,
        choices=StatusChoices.choices,
        default=StatusChoices.ACTIVE,
        db_index=True
    )

    seller = models.ForeignKey(
        UserModel,
        on_delete=models.CASCADE,
        related_name="listings",
    )
    artist = models.ForeignKey(
        "catalog.Artist",
        on_delete=models.PROTECT,
        related_name="listings",
    )
    label = models.ForeignKey(
        "catalog.Label",
        on_delete=models.SET_NULL,
        related_name="listings",
        null=True,
        blank=True,
    )
    genres = ManyToManyField(
        "catalog.Genre",
        related_name="listings",
    )
    favourited_by = ManyToManyField(
        UserModel,
        related_name="favourite_listings",
        blank=True,
    )

    created_at = models.DateTimeField(auto_now_add=True,)
    updated_at = models.DateTimeField(auto_now=True,)


    objects = ListingQuerySet.as_manager()

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            CheckConstraint(condition=Q(price__gt=0), name="listing_price_positive"),
        ]
        indexes = [
            models.Index(fields=["status", "-created_at"]),
        ]

    def __str__(self):
        return f"{self.artist.name}-{self.title}"

    def get_absolute_url(self):
        return reverse("listings:detail", args=[self.id])