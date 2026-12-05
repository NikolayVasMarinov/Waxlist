from datetime import datetime

from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from core.validators import validate_year
from testutils.helpers import make_seller


class CoreTests(TestCase):
    def setUp(self):
        self.password = "StrongPassword123!"
        self.user = make_seller(
            username="vinylbuyer",
            email="vinylbuyer@example.com",
            password=self.password
        )
        self.seller = make_seller(email="seller@example.com")

        seller_group, _ = Group.objects.get_or_create(name="Seller")
        self.seller.groups.add(seller_group)

    def test_home_loads_for_anonymous_and_authenticated_users(self):
        response = self.client.get(reverse("core:home"))
        self.assertEqual(response.status_code, 200)

        self.client.login(username=self.user.username, password=self.password)
        response = self.client.get(reverse("core:home"))
        self.assertEqual(response.status_code, 200)

    def test_only_collector_sees_become_a_seller_form(self):
        action = f'action="{reverse("accounts:become_seller")}"'

        self.client.force_login(self.user)
        response = self.client.get(reverse("core:home"))
        self.assertContains(response, action)

        self.client.force_login(self.seller)
        response = self.client.get(reverse("core:home"))
        self.assertNotContains(response, action)

        self.client.logout()
        response = self.client.get(reverse("core:home"))
        self.assertNotContains(response, action)

    def test_validate_year(self):
        self.assertEqual(validate_year(1950), None)
        self.assertEqual(validate_year(2023), None)
        self.assertRaises(ValidationError, validate_year, 1947)
        self.assertRaises(ValidationError, validate_year, datetime.now().year + 1)
