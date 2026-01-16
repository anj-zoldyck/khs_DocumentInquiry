from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa

def generate_document_pdf(document):
    template = get_template("pdf/document.html")
    html = template.render({"document": document})

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = "attachment; filename=document.pdf"

    pisa.CreatePDF(html, dest=response)
    return response
