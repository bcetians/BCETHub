from django.contrib.sitemaps import Sitemap
from django.db.models import Q
from django.urls import reverse

from .models import Community, CommunityPost, StudentPortfolio


class StaticViewSitemap(Sitemap):
    priority = 0.7
    changefreq = "weekly"

    def items(self):
        return [
            "home",
            "routine",
            "study",
            "notes",
            "assignments",
            "pyq",
            "induction",
            "mess_menu",
            "community",
            "about",
        ]

    def location(self, item):
        return reverse(item)


class CommunitySitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.6

    def items(self):
        return Community.objects.filter(
            is_active=True,
            user__isnull=False,
        ).select_related("user").order_by("pk")

    def location(self, item):
        return reverse("community_page", kwargs={"username": item.user.username})

    def lastmod(self, item):
        return item.created_at


class CommunityPostSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.5

    def items(self):
        return CommunityPost.objects.filter(
            status="PUBLISHED",
            community__is_active=True,
            community__user__isnull=False,
        ).select_related("community__user")

    def location(self, item):
        return reverse(
            "community_post_detail",
            kwargs={
                "username": item.community.user.username,
                "slug": item.slug,
            },
        )

    def lastmod(self, item):
        return item.updated_at


class StudentPortfolioSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.5

    def items(self):
        has_profile_content = (
            Q(full_name__gt="")
            | Q(department__gt="")
            | Q(headline__gt="")
            | Q(bio__gt="")
            | Q(admission_year__isnull=False)
            | Q(current_semester__isnull=False)
            | Q(is_graduated=True)
        )
        return StudentPortfolio.objects.filter(
            is_public=True,
            is_block=False,
        ).filter(has_profile_content).select_related("user").order_by("pk")

    def location(self, item):
        return reverse(
            "student_portfolio_profile",
            kwargs={"username": item.user.username},
        )

    def lastmod(self, item):
        return item.updated_at
