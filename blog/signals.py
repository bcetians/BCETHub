from pathlib import Path
from django.db.models.signals import pre_save, post_delete
from django.dispatch import receiver
from django.core.files.uploadedfile import UploadedFile
from .models import (
    InductionProgram, Notes, NoteImage, PYQ, PYQImage,
    Assignment, Community, CommunityPost, CommunityPostImage,
    StudentPortfolio
)
from .media_utils import (
    validate_media_file, process_uploaded_image,
    process_uploaded_pdf, delete_file_from_storage
)

# list model file fields
FILE_MODELS_MAP = {
    InductionProgram: ['material_file'],
    Notes: ['file'],
    NoteImage: ['image'],
    PYQ: ['file'],
    PYQImage: ['image'],
    Assignment: ['file'],
    Community: ['group_logo', 'banner'],
    CommunityPost: ['cover_image'],
    CommunityPostImage: ['image'],
    StudentPortfolio: ['profile_pic', 'banner', 'resume'],
}

# image only field set
IMAGE_ONLY_FIELDS = {'image', 'cover_image', 'profile_pic', 'banner', 'group_logo'}

# process file before save
@receiver(pre_save)
def handle_model_file_pre_save(sender, instance, **kwargs):
    fields = FILE_MODELS_MAP.get(sender)
    if not fields:
        return

    # check new upload only
    for field_name in fields:
        new_file = getattr(instance, field_name, None)
        # process real uploads
        if new_file and isinstance(new_file, UploadedFile) and not getattr(instance, f'_comp_{field_name}', False):
            is_img_only = field_name in IMAGE_ONLY_FIELDS
            validate_media_file(new_file, is_image_only=is_img_only)
            ext = Path(new_file.name or '').suffix.lower()
            # compress pdf or image
            if ext == '.pdf':
                setattr(instance, field_name, process_uploaded_pdf(new_file))
            else:
                setattr(instance, field_name, process_uploaded_image(new_file))
            setattr(instance, f'_comp_{field_name}', True)

    # delete old file on replace
    if instance.pk:
        try:
            old_obj = sender.objects.filter(pk=instance.pk).first()
            if old_obj:
                for field_name in fields:
                    new_file = getattr(instance, field_name, None)
                    old_file = getattr(old_obj, field_name, None)
                    # remove old file if replaced
                    if old_file and old_file.name:
                        if isinstance(new_file, UploadedFile) or (not new_file and old_file):
                            delete_file_from_storage(old_file)
        except Exception:
            pass

# delete file on delete
@receiver(post_delete)
def handle_model_file_post_delete(sender, instance, **kwargs):
    fields = FILE_MODELS_MAP.get(sender)
    if not fields:
        return
    for field_name in fields:
        f = getattr(instance, field_name, None)
        # delete removed file
        if f:
            delete_file_from_storage(f)
