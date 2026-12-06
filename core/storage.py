
from pathlib import Path

from cloudinary_storage.storage import MediaCloudinaryStorage

import os
from django.conf import settings
from django.core.files.storage import FileSystemStorage


class RoutineLocalStorage(FileSystemStorage):
    def __init__(self, *args, **kwargs):
        super().__init__(
            location=os.path.join(settings.BASE_DIR, "static", "data"),
            base_url="/static/data/",
        )
        
class MixedCloudinaryStorage(MediaCloudinaryStorage):
    IMAGE_EXTENSIONS = {
        ".png", ".jpg", ".jpeg", ".gif", ".webp",
        ".bmp", ".tif", ".tiff", ".ico", ".avif",
        ".jfif", ".heic", ".heif", ".heifs", ".hif",
    }

    VIDEO_EXTENSIONS = {
        ".mp4", ".webm", ".mov", ".avi", ".mkv",
        ".mpeg", ".mpg", ".3gp",
    }

    RAW_EXTENSIONS = {
        ".pdf", ".csv", ".docx", ".doc", ".txt",
        ".zip", ".rar", ".xlsx", ".xls", ".ppt", ".pptx"
    }

    def _get_resource_type(self, name):
        extension = Path(name).suffix.lower()

        # check raw files
        if extension in self.RAW_EXTENSIONS:
            return "raw"

        # check video files
        if extension in self.VIDEO_EXTENSIONS:
            return "video"

        # check image files
        if extension in self.IMAGE_EXTENSIONS:
            return "image"

        lower_name = name.lower()
        # check image folders
        if any(f in lower_name for f in ['profile', 'banner', 'group-logo', 'cover', 'image', 'photo']):
            return "image"

        # default image format
        if not extension:
            return "image"

        return "raw"
