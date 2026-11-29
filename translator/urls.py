from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('translate/', views.translate_experience, name='translate_experience'),
    path('results/<uuid:pk>/', views.translation_results, name='translation_results'),
    path('history/', views.translation_history, name='translation_history'),
]
