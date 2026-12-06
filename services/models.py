from django.db import models


class Service(models.Model):
    title = models.CharField(max_length=120)
    tagline = models.CharField(max_length=200)
    description = models.TextField()
    price_starting_at = models.DecimalField(
        max_digits=8, decimal_places=2, null=True, blank=True
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class ServiceInquiry(models.Model):
    service = models.ForeignKey(
        Service,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="inquiries",
    )
    client_name = models.CharField(max_length=100)
    client_email = models.EmailField()
    project_details = models.TextField()
    is_resolved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Service Inquiries"
        ordering = ["-created_at"]

    def __str__(self):
        return f"Inquiry from {self.client_name} ({self.service or 'General'})"
