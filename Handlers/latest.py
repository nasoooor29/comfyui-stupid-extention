from glob import glob
import os
from pathlib import Path

from numpy import full

from ..utils.logger import logger
from ..utils import routes
from aiohttp import web
import folder_paths

IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".bmp", ".gif")


def find_latest_images_fast(base_path: Path, amount: int) -> list[str]:
    """
    Fast method to find latest images by:
    1. Finding the most recently modified subdirectory
    2. Getting the latest images from that directory
    """
    if not base_path.exists() or not base_path.is_dir():
        return []

    # Collect all directories (including the base path itself)
    dirs_to_check = [base_path]

    # Get immediate subdirectories only (don't recurse deeply)
    subdirs = []
    try:
        subdirs = [d for d in base_path.iterdir() if d.is_dir()]
        dirs_to_check.extend(subdirs)
    except (PermissionError, OSError):
        pass

    # Find the most recently modified directory
    if subdirs:
        try:
            latest_dir = max(
                dirs_to_check, key=lambda d: d.stat().st_mtime if d.exists() else 0
            )
        except (OSError, ValueError):
            latest_dir = base_path
    else:
        latest_dir = base_path

    # Get all image files from the latest directory (non-recursive)
    image_files = []
    try:
        for entry in latest_dir.iterdir():
            if entry.is_file() and entry.suffix.lower() in IMAGE_EXTENSIONS:
                image_files.append((str(entry), entry.stat().st_mtime))
    except (PermissionError, OSError):
        pass

    # If we didn't find enough images in the latest dir, check other dirs
    if len(image_files) < amount:
        for check_dir in dirs_to_check:
            if check_dir == latest_dir:
                continue
            try:
                for entry in check_dir.iterdir():
                    if entry.is_file() and entry.suffix.lower() in IMAGE_EXTENSIONS:
                        image_files.append((str(entry), entry.stat().st_mtime))
            except (PermissionError, OSError):
                continue

    # Sort by modification time and return the latest N
    image_files.sort(key=lambda x: x[1], reverse=True)
    return [path for path, _ in image_files[:amount]]


@routes.get("/stupid/open_dir/{dir_path:.*}")
async def open_dir(request):
    output_dir = folder_paths.get_output_directory()
    if not os.path.exists(output_dir) or not os.path.isdir(output_dir):
        return web.json_response({"error": "Output directory not found"}, status=404)
    dir_path = request.match_info["dir_path"]
    full_path = os.path.join(output_dir, dir_path)
    if not os.path.exists(full_path) or not os.path.isdir(full_path):
        return web.json_response({"error": "Directory not found"}, status=404)

    try:
        if os.name == "nt":  # Windows
            os.startfile(full_path)
        elif os.name == "posix":  # macOS or Linux
            if sys.platform == "darwin":  # macOS
                subprocess.run(["open", full_path])
            else:  # Linux
                subprocess.run(["xdg-open", full_path])
        else:
            return web.json_response({"error": "Unsupported OS"}, status=400)

        return web.json_response({"message": "Directory opened successfully"})
    except Exception as e:
        logger.error(f"Error opening directory: {str(e)}")
        return web.json_response({"error": "Failed to open directory"}, status=500)


@routes.get("/stupid/img/{img_path:.*}")
async def get_image(request):
    img_path = request.match_info["img_path"]
    output_dir = folder_paths.get_output_directory()
    full_path = os.path.join(output_dir, img_path)

    if not os.path.exists(full_path) or not os.path.isfile(full_path):
        return web.json_response({"error": "Image not found"}, status=404)

    return web.FileResponse(full_path)


@routes.get("/stupid/latest")
async def output(request):
    output_dir = folder_paths.get_output_directory()

    data_str = request.query.get("paths", "")
    amount_of_imgs = int(request.query.get("amount", 1))

    if not data_str:
        return web.json_response({"error": "No paths provided"}, status=400)
    # get the provided paths split by comma and strip whitespace
    paths = [path.strip() for path in data_str.split(",")]
    # filter out empty paths
    paths = [path for path in paths if path]
    # if paths is empty after filtering, return an error
    if not paths:
        return web.json_response({"error": "No valid paths provided"}, status=400)
    # convert paths to Path objects
    paths = [Path(os.path.join(output_dir, path)) for path in paths]
    # now find the latest n files among the provided dirs key is the path and the value is the imgs arr
    result = {}
    for path in paths:
        if not path.exists() or not path.is_dir():
            logger.warning(
                f"Provided path does not exist or is not a directory: {path}"
            )
            continue

        # Use fast method to find latest images
        latest_files = find_latest_images_fast(path, amount_of_imgs)

        # Only add to result if there are files found
        if latest_files:
            # Use relative path as key
            relative_path = os.path.relpath(path, output_dir)
            result[relative_path] = [
                os.path.relpath(file, output_dir) for file in latest_files
            ]

    return web.json_response(
        {
            "message": "Hello from the example route!",
            "output_dir": output_dir,
            "latest_files": result,
        }
    )
