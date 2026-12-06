from django.core.mail import send_mail
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import ServiceInquiry


@receiver(post_save, sender=ServiceInquiry)
def notify_admin_on_new_inquiry(sender, instance, created, **kwargs):
    if created:
        subject = f"New Service Inquiry from {instance.client_name}"
        message = (
            f"Client: {instance.client_name} ({instance.client_email})\n"
            f"Service: {instance.service or 'General'}\n\n"
            f"Details:\n{instance.project_details}"
        )
        # Prints directly in your terminal while EMAIL_BACKEND is console
        send_mail(
            subject=subject,
            message=message,
            from_email="noreply@devpulse.local",
            recipient_list=["admin@devpulse.local"],
            fail_silently=True,
        )
