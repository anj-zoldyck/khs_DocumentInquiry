import uuid
from django.db import models


class DocumentRequest(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Processing', 'Processing'),
        ('For Approval', 'For Approval'),
        ('Ready for Pickup', 'Ready for Pickup'),
    ]

    request_code = models.CharField(
        max_length=20,
        unique=True,
        editable=False
    )

    name = models.CharField(max_length=255)
    address = models.TextField()
    contact = models.CharField(max_length=20)
    email = models.EmailField(blank=True, null=True)
    document_type = models.CharField(max_length=100)
    purpose = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    date_requested = models.DateTimeField(auto_now_add=True)
    date_completed = models.DateTimeField(null=True, blank=True)

    # ✅ QR Code (already working)
    qr_code = models.ImageField(upload_to='qr_codes/', blank=True, null=True)

    # ✅ NEW: Uploaded requirements (optional)
    requirements = models.FileField(
        upload_to='requirements/',
        blank=True,
        null=True
    )

    # ✅ NEW: Generated PDF document
    pdf_file = models.FileField(
        upload_to='generated_pdfs/',
        blank=True,
        null=True
    )

    def save(self, *args, **kwargs):
        if not self.request_code:
            self.request_code = f"SM-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.request_code

