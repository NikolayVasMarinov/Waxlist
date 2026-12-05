from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.contrib.messages import get_messages
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

import inquiries
from testutils.helpers import make_seller, make_image

User = get_user_model()

class AccountViewsTest(TestCase):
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

    def test_register_page_loads(self):
        response = self.client.get(reverse("accounts:register"))
        self.assertEqual(response.status_code, 200)

    def test_valid_registration_creates_collector_and_logs_them_in(self):
        response = self.client.post(
            reverse("accounts:register"),
            data={
                "username": "newcollector",
                "email": "collector@example.com",
                "password1": "StrongPassword123!",
                "password2": "StrongPassword123!",
            },
        )

        self.assertRedirects(response, reverse("core:home"), fetch_redirect_response=False)

        user = User.objects.get(username="newcollector")

        self.assertTrue(user.groups.filter(name="Collector").exists())
        self.assertFalse(user.groups.filter(name="Seller").exists())
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

        self.assertEqual(user.email, "collector@example.com")
        self.assertTrue(user.check_password("StrongPassword123!"))

    def test_duplicate_or_different_casing_email_is_rejected(self):
        for email in (self.user.email, self.user.email.upper()):
            with self.subTest(email=email):
                response = self.client.post(
                    reverse("accounts:register"),
                    data={
                        "username": "newcollector",
                        "email": email,
                        "password1": "StrongPassword123!",
                        "password2": "StrongPassword123!",
                    },
                )

                self.assertEqual(response.status_code, 200)
                self.assertIn("email", response.context["form"].errors)
                self.assertFalse(User.objects.filter(username="newcollector").exists())

    def test_mismatched_passwords_show_error_no_user_is_created(self):
        response = self.client.post(
            reverse("accounts:register"),
            data={
                "username": "newcollector",
                "email": "collector@example.com",
                "password1": "StrongPassword123!",
                "password2": "MismatchedPassword",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("password2", response.context["form"].errors)
        self.assertFalse(User.objects.filter(username="newcollector").exists())

    def test_login_works_with_correct_credentials(self):
        response = self.client.post(
            reverse("accounts:login"),
            data={
                "username": self.user.username,
                "password": self.password,
            },
        )

        self.assertRedirects(response, reverse("core:home"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.user.pk)

    def test_login_wrong_password_shows_error(self):
        response = self.client.post(
            reverse("accounts:login"),
            data={
                "username": self.user.username,
                "password": "wrongpassword",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].non_field_errors())
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_via_post_and_get_is_rejected(self):
        self.client.login(username=self.user.username, password=self.password)
        response = self.client.post(reverse("accounts:logout"))

        self.assertRedirects(response, reverse("core:home"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_via_get_is_rejected(self):
        self.client.login(username=self.user.username, password=self.password)
        response = self.client.get(reverse("accounts:logout"))

        self.assertEqual(response.status_code, 405)
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.user.pk)

    def test_become_a_seller_adds_the_group_once(self):
        self.client.login(username=self.user.username, password=self.password)
        self.assertFalse(self.user.groups.filter(name="Seller").exists())

        first = self.client.post(reverse("accounts:become_seller"))
        self.assertRedirects(first, reverse("core:home"))
        self.assertEqual([m.level_tag for m in get_messages(first.wsgi_request)], ["success"])
        self.assertTrue(self.user.groups.filter(name="Seller").exists())

        second = self.client.post(reverse("accounts:become_seller"))
        self.assertRedirects(second, reverse("core:home"))
        self.assertEqual([m.level_tag for m in get_messages(second.wsgi_request)], ["info"])
        self.assertTrue(self.user.groups.filter(name="Seller").exists())

    def test_become_a_seller_anonymous_user_redirected_to_login(self):
        response = self.client.post(reverse("accounts:become_seller"))

        self.assertRedirects(response, reverse("accounts:login") + "?next=" + reverse("accounts:become_seller"))

    def test_is_seller_is_true_for_sellers_and_false_for_collectors(self):
        self.assertTrue(self.seller.is_seller)
        self.assertFalse(self.user.is_seller)

    def test_profile_page_shows_username_in_url(self):
        response = self.client.get(reverse("accounts:detail", kwargs={"username": self.seller.username}))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "accounts/profile.html")

    def test_profile_page_unknown_username_gets_404(self):
        response = self.client.get(reverse("accounts:detail", kwargs={"username": "unknown"}))

        self.assertEqual(response.status_code, 404)

    def test_anonymous_user_redirected_from_edit_profile(self):
        response = self.client.get(reverse("accounts:edit"))

        self.assertRedirects(response, reverse("accounts:login") + "?next=" + reverse("accounts:edit"))

    def test_user_can_update_profile_fields(self):
        self.client.login(username=self.user.username, password=self.password)
        response = self.client.post(
            reverse("accounts:edit"),
            data={
                "first_name": "New",
                "email": "new@example.com",
                "avatar": make_image("me.png"),
                "bio": "Description",
                "country": "US",
                "city": "New York",
            }
        )

        self.assertRedirects(response, reverse("accounts:detail", kwargs={"username": self.user.username}))

        self.user.refresh_from_db()

        self.assertEqual(self.user.first_name, "New")
        self.assertEqual(self.user.email, "new@example.com")
        self.assertTrue(self.user.avatar)
        self.assertEqual(self.user.bio, "Description")
        self.assertEqual(self.user.country, "US")
        self.assertEqual(self.user.city, "New York")

    def test_avatar_uploaded_is_not_an_image(self):
        self.client.login(username=self.user.username, password=self.password)
        response = self.client.post(
            reverse("accounts:edit"),
            data={
                "avatar": SimpleUploadedFile("x.png", b"not an image", content_type="image/png"),
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("avatar", response.context["form"].errors)

    def test_edit_profile_rejects_email_that_belongs_to_another_user(self):
        self.client.login(username=self.user.username, password=self.password)
        for email in (self.seller.email, self.seller.email.upper()):
            with self.subTest(email=email):
                response = self.client.post(
                    reverse("accounts:edit"),
                    data={
                        "email": email,
                    },
                )

                self.assertEqual(response.status_code, 200)
                self.assertIn("email", response.context["form"].errors)
                self.assertEqual(self.user.email, "vinylbuyer@example.com")

    def test_edit_profile_cant_change_username(self):
        self.client.login(username=self.user.username, password=self.password)
        response = self.client.post(
            reverse("accounts:edit"),
            data={
                "email": self.user.email,
                "first_name": "Updated",
                "username": "newcollector",
            },
        )
        self.assertRedirects(response, reverse("accounts:detail", kwargs={"username": self.user.username}))

        self.user.refresh_from_db()

        self.assertEqual(self.user.first_name, "Updated")
        self.assertEqual(self.user.username, "vinylbuyer")

    def test_collector_and_seller_groups_exist(self):
        collector_group = Group.objects.get(name="Collector")
        seller_group = Group.objects.get(name="Seller")

        self.assertTrue(
            collector_group.permissions.filter(
                codename="add_inquiry",
                content_type__app_label="inquiries",
            ).exists()
        )
        self.assertTrue(
            seller_group.permissions.filter(
                codename="add_listing",
                content_type__app_label="listings",
            ).exists()
        )

