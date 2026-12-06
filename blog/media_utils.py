import os
import io
from pathlib import Path
from PIL import Image
from django.core.files.base import ContentFile
from django.core.files.uploadedfile import InMemoryUploadedFile
from django.core.exceptions import ValidationError
from django.conf import settings

# load heif support
try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except Exception:
    pass

# pypdf import
try:
    from pypdf import PdfReader, PdfWriter
except Exception:
    PdfReader = None
    PdfWriter = None

# allowed image formats
ALLOWED_IMAGE_EXTS = {
    '.png', '.jpg', '.jpeg', '.gif', '.webp',
    '.jfif', '.heic', '.heif', '.heifs', '.hif',
    '.bmp', '.avif', '.tiff', '.tif'
}

# blocked video formats
VIDEO_EXTS = {
    '.mp4', '.mkv', '.mov', '.avi', '.webm',
    '.flv', '.wmv', '.3gp', '.mpeg', '.mpg', '.m4v'
}

MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10 mb limit
MAX_PDF_SIZE = 10 * 1024 * 1024    # 10 mb limit

# check file rules
def validate_media_file(uploaded_file, is_image_only=False):
    if not uploaded_file:
        return
    name = (uploaded_file.name or '').lower()
    ext = Path(name).suffix.lower()

    # block video files
    if ext in VIDEO_EXTS:
        raise ValidationError("Video files not allowed. Upload image or pdf.")

    if is_image_only:
        if ext not in ALLOWED_IMAGE_EXTS:
            raise ValidationError("Only image files allowed.")
    else:
        if ext != '.pdf' and ext not in ALLOWED_IMAGE_EXTS:
            raise ValidationError("Only pdf and image files allowed.")

    # check file size
    if uploaded_file.size > 25 * 1024 * 1024:
        raise ValidationError("File too large. Maximum size is 25MB.")

# compress uploaded image
def process_uploaded_image(uploaded_file, max_width=1920, max_height=1920):
    if not uploaded_file:
        return uploaded_file

    name = uploaded_file.name or 'image.jpg'
    ext = Path(name).suffix.lower()

    # block video files
    if ext in VIDEO_EXTS:
        raise ValidationError("Video files not allowed.")

    # keep gif files
    if ext == '.gif':
        return uploaded_file

    try:
        img_bytes = uploaded_file.read()
        uploaded_file.seek(0)
        img = Image.open(io.BytesIO(img_bytes))

        # resize big photo
        img.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)

        output = io.BytesIO()
        out_ext = '.jpg'
        content_type = 'image/jpeg'

        # handle transparent png
        if ext == '.png' and img.mode in ('RGBA', 'LA'):
            img.save(output, format='PNG', optimize=True)
            out_ext = '.png'
            content_type = 'image/png'
        else:
            # convert to rgb
            if img.mode != 'RGB':
                img = img.convert('RGB')
            img.save(output, format='JPEG', quality=82, optimize=True)

        base_name = Path(name).stem
        new_filename = f"{base_name}{out_ext}"
        output.seek(0)

        # return compressed file
        return InMemoryUploadedFile(
            file=output,
            field_name=uploaded_file.field_name if hasattr(uploaded_file, 'field_name') else None,
            name=new_filename,
            content_type=content_type,
            size=output.getbuffer().nbytes,
            charset=None
        )
    except Exception:
        # return original file
        uploaded_file.seek(0)
        return uploaded_file

# compress large pdf
def process_uploaded_pdf(uploaded_file):
    if not uploaded_file or not PdfReader or not PdfWriter:
        return uploaded_file

    name = (uploaded_file.name or '').lower()
    if not name.endswith('.pdf'):
        return uploaded_file

    # check pdf size
    if uploaded_file.size <= MAX_PDF_SIZE:
        return uploaded_file

    try:
        pdf_bytes = uploaded_file.read()
        uploaded_file.seek(0)
        r = PdfReader(io.BytesIO(pdf_bytes))
        w = PdfWriter()
        for p in r.pages:
            w.add_page(p)

        # compress page images
        for page in w.pages:
            for img in page.images:
                try:
                    im = Image.open(io.BytesIO(img.data)).convert('RGB')
                    im.thumbnail((1100, 1100), Image.Resampling.LANCZOS)
                    out_img = io.BytesIO()
                    im.save(out_img, format='JPEG', quality=60, optimize=True)
                    img.replace(Image.open(out_img))
                except Exception:
                    pass
            page.compress_content_streams()

        out_pdf = io.BytesIO()
        w.write(out_pdf)
        out_pdf.seek(0)

        new_size = out_pdf.getbuffer().nbytes
        if new_size < uploaded_file.size:
            return InMemoryUploadedFile(
                file=out_pdf,
                field_name=uploaded_file.field_name if hasattr(uploaded_file, 'field_name') else None,
                name=uploaded_file.name,
                content_type='application/pdf',
                size=new_size,
                charset=None
            )
    except Exception:
        pass

    uploaded_file.seek(0)
    return uploaded_file

# delete old file
def delete_file_from_storage(field_file):
    if not field_file or not field_file.name:
        return
    try:
        # delete from storage
        field_file.storage.delete(field_file.name)
    except Exception:
        pass
    try:
        # delete local file
        local_path = os.path.join(settings.MEDIA_ROOT, field_file.name)
        if os.path.exists(local_path):
            os.remove(local_path)
    except Exception:
        pass
