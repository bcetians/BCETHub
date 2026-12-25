
import csv
import re
from pathlib import Path

import cloudinary
import cloudinary.api
import cloudinary.uploader
from decouple import config


BASE_DIR = Path(__file__).resolve().parent
MEDIA_DIR = BASE_DIR / "media"
REPORT_FILE = BASE_DIR / "cloudinary_upload_report.csv"
PREFIX = "media"

IMAGE_EXTENSIONS = {
    ".png", ".jpg", ".jpeg", ".gif", ".webp",
    ".bmp", ".tif", ".tiff", ".ico", ".avif",
    ".jfif", ".heic", ".heif", ".heifs", ".hif",
}

cloudinary.config(
    cloud_name=config("CLOUDINARY_CLOUD_NAME"),
    api_key=config("CLOUDINARY_API_KEY"),
    api_secret=config("CLOUDINARY_API_SECRET"),
    secure=True,
)


def get_asset_details(file_path):
    relative_path = file_path.relative_to(MEDIA_DIR).as_posix()

    if file_path.suffix.lower() in IMAGE_EXTENSIONS:
        resource_type = "image"
        relative_id = file_path.relative_to(MEDIA_DIR).with_suffix("").as_posix()
    else:
        resource_type = "raw"
        relative_id = relative_path

    public_id = f"{PREFIX}/{relative_id}"
    return relative_path, resource_type, public_id


def get_status_code(exc):
    status_code = getattr(exc, "http_code", None)

    if status_code is None:
        status_code = getattr(exc, "status_code", None)

    response = getattr(exc, "response", None)

    if status_code is None and response is not None:
        status_code = getattr(response, "status_code", None)

    if status_code is None:
        match = re.search(r"\bError\s+(\d{3})\b", str(exc))
        if match:
            status_code = int(match.group(1))

    return status_code


def asset_exists(public_id, resource_type):
    try:
        cloudinary.api.resource(
            public_id,
            resource_type=resource_type,
            type="upload",
        )
        return True

    except Exception as exc:
        if get_status_code(exc) == 404:
            return False
        raise


def upload_file(file_path):
    relative_path, resource_type, public_id = get_asset_details(file_path)

    if asset_exists(public_id, resource_type):
        print(f"SKIPPED: {relative_path}")

        return {
            "file": relative_path,
            "resource_type": resource_type,
            "public_id": public_id,
            "status": "SKIPPED",
            "url": "",
            "error": "",
        }

    result = cloudinary.uploader.upload(
        str(file_path),
        public_id=public_id,
        resource_type=resource_type,
        type="upload",
        overwrite=False,
        use_filename=False,
        unique_filename=False,
        timeout=120,
    )

    url = result.get("secure_url", "")
    print(f"UPLOADED: {relative_path}")
    print(url)

    return {
        "file": relative_path,
        "resource_type": resource_type,
        "public_id": result.get("public_id", public_id),
        "status": "UPLOADED",
        "url": url,
        "error": "",
    }


def save_report(results):
    with REPORT_FILE.open(
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as report:
        writer = csv.DictWriter(
            report,
            fieldnames=[
                "file",
                "resource_type",
                "public_id",
                "status",
                "url",
                "error",
            ],
        )
        writer.writeheader()
        writer.writerows(results)


def main():
    if not MEDIA_DIR.is_dir():
        raise SystemExit(f"Media folder not found: {MEDIA_DIR}")

    files = sorted(
        path for path in MEDIA_DIR.rglob("*")
        if path.is_file() and path.resolve() != REPORT_FILE.resolve()
    )

    print(f"Cloudinary: {config('CLOUDINARY_CLOUD_NAME')}")
    print(f"Media folder: {MEDIA_DIR}")
    print(f"Files found: {len(files)}")

    results = []

    for index, file_path in enumerate(files, start=1):
        relative_path = file_path.relative_to(MEDIA_DIR).as_posix()
        print(f"\n[{index}/{len(files)}] {relative_path}")

        try:
            result = upload_file(file_path)

        except Exception as exc:
            _, resource_type, public_id = get_asset_details(file_path)
            print(f"FAILED: {exc}")

            result = {
                "file": relative_path,
                "resource_type": resource_type,
                "public_id": public_id,
                "status": "FAILED",
                "url": "",
                "error": str(exc),
            }

        results.append(result)
        save_report(results)

    uploaded = sum(row["status"] == "UPLOADED" for row in results)
    skipped = sum(row["status"] == "SKIPPED" for row in results)
    failed = sum(row["status"] == "FAILED" for row in results)

    print("\nUpload summary")
    print(f"Total: {len(results)}")
    print(f"Uploaded: {uploaded}")
    print(f"Skipped: {skipped}")
    print(f"Failed: {failed}")
    print(f"Report: {REPORT_FILE}")


if __name__ == "__main__":
    main()
