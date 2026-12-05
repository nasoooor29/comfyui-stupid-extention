"""
Custom route decorators that automatically handle hot reload by removing old routes
"""

import server
from functools import wraps

from .logger import logger


def _remove_existing_route(path, method):
    """Remove existing route from both RouteTableDef and app router"""
    routes = server.PromptServer.instance.routes
    app = server.PromptServer.instance.app

    # Remove from RouteTableDef (the decorator registry)
    if hasattr(routes, "_items"):
        routes._items = [
            route
            for route in routes._items
            if not (
                hasattr(route, "method")
                and route.method == method
                and hasattr(route, "path")
                and route.path == path
            )
        ]

    # Remove from app router (already registered routes)
    if hasattr(app, "router") and hasattr(app.router, "_resources"):
        resources_to_remove = [
            resource
            for resource in app.router._resources
            if hasattr(resource, "_path") and resource._path == path
        ]
        for resource in resources_to_remove:
            logger.debug(f"Removing existing route: {method} {path}")
            app.router._resources.remove(resource)


def get(path):
    """GET route decorator with auto hot-reload cleanup"""
    _remove_existing_route(path, "GET")
    routes = server.PromptServer.instance.routes
    return routes.get(path)


def post(path):
    """POST route decorator with auto hot-reload cleanup"""
    _remove_existing_route(path, "POST")
    routes = server.PromptServer.instance.routes
    return routes.post(path)


def put(path):
    """PUT route decorator with auto hot-reload cleanup"""
    _remove_existing_route(path, "PUT")
    routes = server.PromptServer.instance.routes
    return routes.put(path)


def delete(path):
    """DELETE route decorator with auto hot-reload cleanup"""
    _remove_existing_route(path, "DELETE")
    routes = server.PromptServer.instance.routes
    return routes.delete(path)


def patch(path):
    """PATCH route decorator with auto hot-reload cleanup"""
    _remove_existing_route(path, "PATCH")
    routes = server.PromptServer.instance.routes
    return routes.patch(path)
