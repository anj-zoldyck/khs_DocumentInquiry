from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import DocumentRequest
from .utils import generate_qr_code

@receiver(post_save, sender=DocumentRequest)
def create_qr_code(sender, instance, created, **kwargs):
    if created:
        generate_qr_code(instance)
        instance.save()
