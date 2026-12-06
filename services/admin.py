from django.contrib import admin
from .models import Service, ServiceInquiry


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("title", "price_starting_at", "is_active")
    list_filter = ("is_active",)


@admin.register(ServiceInquiry)
class ServiceInquiryAdmin(admin.ModelAdmin):
    list_display = ("client_name", "client_email", "service", "is_resolved", "created_at")
    list_filter = ("is_resolved", "service")
    search_fields = ("client_name", "client_email", "project_details")
