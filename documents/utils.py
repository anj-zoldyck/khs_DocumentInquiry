import qrcode
from io import BytesIO
from django.core.files import File

def generate_qr_code(document):
    qr = qrcode.make(document.request_code)
    buffer = BytesIO()
    qr.save(buffer)

    document.qr_code.save(
        f"{document.request_code}.png",
        File(buffer),
        save=False
    )
