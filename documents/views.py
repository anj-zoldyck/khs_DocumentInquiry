from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from .forms import DocumentRequestForm
from .models import DocumentRequest
from .pdf import generate_document_pdf
from .models import DocumentRequest
from django.db.models import Count, Avg, F, ExpressionWrapper, DurationField
from django.db.models.functions import TruncDate
from datetime import timedelta
from django.utils.timezone import now
import random, os
from reportlab.pdfgen import canvas
from django.conf import settings
from django.core.mail import send_mail
from django.db import models


def landing_page(request):
    return render(request, "landing.html")

def track_request(request):
    document = None
    error = None

    if request.method == "POST":
        request_code = request.POST.get("request_code")

        if request_code:
            try:
                document = DocumentRequest.objects.get(
                    request_code=request_code
                )
            except DocumentRequest.DoesNotExist:
                error = "Request code not found."
        else:
            error = "Please enter a request code."

    context = {
        "document": document,
        "error": error
    }

    return render(request, "documents/track.html", context)

@login_required
def staff_dashboard(request):
    requests = DocumentRequest.objects.all().order_by("-date_requested")

    context = {
        "requests": requests
    }

    return render(request, "staff/dashboard.html", context)

def print_document(request, request_code):
    document = DocumentRequest.objects.get(request_code=request_code)
    return generate_document_pdf(document)


def analytics_dashboard(request):
    total_requests = DocumentRequest.objects.count()
    by_status = (
        DocumentRequest.objects
        .values("status")
        .annotate(total=Count("id"))
    )

    context = {
        "total_requests": total_requests,
        "by_status": by_status
    }

    return render(request, "admin/analytics.html", context)

def generate_request_code():
    return f"SM-{random.randint(1000, 9999)}"

def request_document(request):
    form = DocumentRequestForm()
    qr_document = None

    if request.method == "POST":
        form = DocumentRequestForm(request.POST)
        if form.is_valid():
            document = form.save(commit=False)

            # Save email for notifications
            document.email = request.POST.get("email")

            # Generate unique request code
            document.request_code = generate_request_code()
            document.status = "Pending"

            document.save()  # triggers QR generation
            qr_document = document

            return render(
                request,
                "documents/request_confirmation.html",
                {"document": qr_document}
            )

    return render(request, "documents/request.html", {"form": form})


# Helper: check if user is staff/admin
def is_staff_user(user):
    return user.is_staff or user.is_superuser

@login_required
@user_passes_test(is_staff_user)
def staff_dashboard(request):
    query = request.GET.get("q")
    status_filter = request.GET.get("status")

    requests = DocumentRequest.objects.all().order_by("-date_requested")

    if query:
        requests = requests.filter(
            request_code__icontains=query
        ) | requests.filter(
            name__icontains=query
        )

    if status_filter:
        requests = requests.filter(status=status_filter)

    return render(request, "documents/dashboard.html", {
        "requests": requests,
        "status_choices": ["Pending", "Processing", "For Approval", "Ready for Pickup"]
    })


@login_required
@user_passes_test(is_staff_user)
def update_request_status(request, request_id):
    if request.method == "POST":
        doc = get_object_or_404(DocumentRequest, id=request_id)
        new_status = request.POST.get("status")
        doc.status = new_status

        if new_status == "Ready for Pickup":
            doc.date_completed = now()

        doc.save()

        # 📩 Send Email Notification
        if doc.email:
            send_mail(
                subject="Barangay Document Update",
                message=f"""
Hello {doc.name},

Your request ({doc.request_code}) is now:
{doc.status}

Please visit the barangay office if needed.

Thank you.
Barangay Santa Monica
""",
                from_email=None,
                recipient_list=[doc.email],
                fail_silently=True
            )

    return redirect("staff_dashboard")


#generate pdf
@login_required
@user_passes_test(is_staff_user)
def generate_pdf(request, request_id):
    doc = get_object_or_404(DocumentRequest, id=request_id)

    # Ensure the directory exists
    file_path = f"generated_pdfs/{doc.request_code}.pdf"
    full_path = os.path.join(settings.MEDIA_ROOT, file_path)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)  # <-- This line creates the folder if missing

    # Generate PDF
    c = canvas.Canvas(full_path)
    c.setFont("Helvetica", 12)
    c.drawString(100, 750, "Barangay Santa Monica")
    c.drawString(100, 730, f"Document Type: {doc.document_type}")
    c.drawString(100, 710, f"Name: {doc.name}")
    c.drawString(100, 690, f"Address: {doc.address}")
    c.drawString(100, 670, f"Purpose: {doc.purpose}")
    c.drawString(100, 650, f"Status: {doc.status}")
    c.save()

    # Save the PDF path in the model
    doc.pdf_file = file_path
    doc.save()

    return redirect("staff_dashboard")


#analytics dashboard
@login_required
@user_passes_test(is_staff_user)
def analytics_dashboard(request):
    # 1️⃣ Daily requests
    daily_requests = (
        DocumentRequest.objects
        .annotate(date=TruncDate("date_requested"))
        .values("date")
        .annotate(total=Count("id"))
        .order_by("date")
    )

    # 2️⃣ Most requested documents
    document_stats = (
        DocumentRequest.objects
        .values("document_type")
        .annotate(total=Count("id"))
        .order_by("-total")
    )

    # 3️⃣ Average processing time (completed only)
    completed_requests = DocumentRequest.objects.exclude(date_completed__isnull=True)

    avg_processing_time = completed_requests.aggregate(
        avg_time=Avg(
            models.ExpressionWrapper(
                models.F("date_completed") - models.F("date_requested"),
                output_field=models.DurationField()
            )
        )
    )["avg_time"]

    avg_days = avg_processing_time.days if avg_processing_time else 0

    return render(request, "documents/analytics.html", {
        "daily_requests": daily_requests,
        "document_stats": document_stats,
        "avg_days": avg_days
    })
