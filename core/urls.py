from django.contrib import admin
from django.urls import path, include
from django.contrib.sitemaps.views import sitemap
from django.conf import settings
from django.conf.urls.static import static
from blog.sitemaps import (
    CommunityPostSitemap,
    CommunitySitemap,
    StaticViewSitemap,
    StudentPortfolioSitemap,
)

sitemaps = {
    'static': StaticViewSitemap,
    'communities': CommunitySitemap,
    'community_posts': CommunityPostSitemap,
    'student_profiles': StudentPortfolioSitemap,
}

urlpatterns = [
    path('dashboard/admin/20101720082004/', admin.site.urls),
    path('sitemap.xml', sitemap, {'sitemaps': sitemaps}, name='django.contrib.sitemaps.views.sitemap'),
    path('', include('blog.urls')),
]

# Custom Error Handlers
handler403 = 'blog.views.custom_403'
handler404 = 'blog.views.custom_404'
handler500 = 'blog.views.custom_500'

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)