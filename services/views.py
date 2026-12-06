from django.contrib import messages
from django.shortcuts import render, redirect
from .models import Service, ServiceInquiry


def service_list_view(request):
    services = Service.objects.filter(is_active=True)

    if request.method == "POST":
        service_id = request.POST.get("service_id")
        client_name = request.POST.get("client_name", "").strip()
        client_email = request.POST.get("client_email", "").strip()
        project_details = request.POST.get("project_details", "").strip()

        if client_name and client_email and project_details:
            selected_service = (
                Service.objects.filter(id=service_id).first() if service_id else None
            )
            ServiceInquiry.objects.create(
                service=selected_service,
                client_name=client_name,
                client_email=client_email,
                project_details=project_details,
            )
            messages.success(
                request, f"Thanks {client_name}! Your inquiry has been received."
            )
            return redirect("service_list")

    return render(request, "services/service_list.html", {"services": services})
