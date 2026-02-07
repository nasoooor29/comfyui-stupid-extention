# Register the route with auto hot-reload cleanup
from ..utils import routes
from aiohttp import web


@routes.get("/stupid/example")
async def get_version(request):
    return web.json_response({"message": "Hello from the example route!"})
