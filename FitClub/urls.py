from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from ilovalar import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('register/', views.register, name='register'),
    path('accounts/register/', views.register),
    path('accounts/', include('django.contrib.auth.urls')),
    path('', views.landing_page, name='landing_page'),
    path('home/', views.home, name='home'),
    path('trainer/<int:trainer_id>/', views.trainer_detail, name='trainer_detail'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('buy-membership/<int:plan_id>/', views.buy_membership, name='buy_membership'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
