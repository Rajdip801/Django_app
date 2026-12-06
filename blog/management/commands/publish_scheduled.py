from django.core.management.base import BaseCommand
from django.utils import timezone
from blog.models import Post


class Command(BaseCommand):
    help = "Automatically publishes scheduled blog posts whose publish_at time has arrived."

    def handle(self, *args, **options):
        now = timezone.now()
        published_count = Post.objects.filter(
            status="scheduled",
            publish_at__lte=now,
        ).update(status="published")

        self.stdout.write(
            self.style.SUCCESS(f"Automation complete: published {published_count} post(s).")
        )
