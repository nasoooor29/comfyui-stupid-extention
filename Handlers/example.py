# Register the route with auto hot-reload cleanup
from glob import glob
import os
from pathlib import Path

from ..utils.logger import logger
from ..utils import routes
from aiohttp import web
import folder_paths


WILDCARD_PATH = os.path.join(folder_paths.get_user_directory(), "wildcards")


# Register the route with auto hot-reload cleanup
@routes.get("/stupid/wildcards")
async def crawl_wildcard_paths(request):
    if not os.path.exists(WILDCARD_PATH):
        return web.json_response([])
    a1 = [
        os.path.join(root, file)
        for root, _, files in os.walk(WILDCARD_PATH)
        for file in files
    ]
    # only txt files
    a1 = [file for file in a1 if file.endswith(".txt")]
    stripped_a1 = [os.path.relpath(path, WILDCARD_PATH) for path in a1]
    trimmed_ext = [file.split(".", -1)[0].replace("\\", "/") for file in stripped_a1]
    # return trimmed_ext
    return web.json_response(trimmed_ext)


@routes.get("/stupid/wildcards/{wildcard_path:.*}")
async def get_wildcard_content(request):
    wildcard_path = request.match_info["wildcard_path"]
    full_path = os.path.join(WILDCARD_PATH, wildcard_path + ".txt")
    logger.debug(f"Requested wildcard path: {wildcard_path}, full path: {full_path}")
    if not os.path.exists(full_path):
        return web.json_response({"error": "File not found"}, status=404)
    with open(full_path, "r") as f:
        content = f.read()
    return web.json_response({"content": content})


@routes.get("/stupid/open_wildcard_folder")
async def open_wildcard_folder(request):
    folder_path = WILDCARD_PATH
    if not os.path.exists(folder_path):
        return web.json_response({"error": "Folder not found"}, status=404)
    os.startfile(folder_path)
    return web.json_response({"message": "Folder opened successfully"})


@routes.put("/stupid/wildcards/{wildcard_path:.*}")
async def update_wildcard_content(request):
    wildcard_path = request.match_info["wildcard_path"]
    full_path = os.path.join(WILDCARD_PATH, wildcard_path + ".txt")
    logger.debug(f"Updating wildcard path: {wildcard_path}, full path: {full_path}")

    if not os.path.exists(full_path):
        return web.json_response({"error": "File not found"}, status=404)

    try:
        data = await request.json()
        content = data.get("content", "")

        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(full_path), exist_ok=True)

        with open(full_path, "w") as f:
            f.write(content)

        logger.info(f"Successfully updated wildcard: {wildcard_path}")
        return web.json_response(
            {"message": "File updated successfully", "content": content}
        )
    except Exception as e:
        logger.error(f"Error updating wildcard {wildcard_path}: {str(e)}")
        return web.json_response({"error": str(e)}, status=500)
