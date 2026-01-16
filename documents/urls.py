from django.urls import path
from . import views

urlpatterns = [
    #Residents URLS
    path("track/", views.track_request, name="track_request"),
    path("request/", views.request_document, name="request_document"),
    #path('request_confirmation/', views.request_confirmation, name='request_confirmation'),

     # Staff/Admin URLs
    path('dashboard/', views.staff_dashboard, name='staff_dashboard'),
    path("update-status/<int:request_id>/", views.update_request_status, name="update_status"),
    path("generate-pdf/<int:request_id>/", views.generate_pdf, name="generate_pdf"),
    #path('manage_uploads/<int:pk>/', views.manage_uploads, name='manage_uploads'),
    path("analytics/", views.analytics_dashboard, name="analytics_dashboard"),
]
