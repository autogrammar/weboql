"""Static HTML page serving for WebOQL.

The sibling ``oqlos`` distribution ships a shared helper for serving static
HTML pages, but it lives in a private module (``oqlos.shared._endpoint_helpers``)
that is not always importable: the installed ``oqlos`` namespace can shadow the
source tree, and the helper itself depends on ``oqlos.errors``.

Because ``weboql.main`` imports that helper at module scope, an unimportable
helper breaks the whole application import - and with it every pytest
collection that imports the app. This module provides the same behaviour
locally so the application import never depends on the optional helper.
"""

from __future__ import annotations

from pathlib import Path

from fastapi.responses import FileResponse, HTMLResponse


def serve_html_page(
    file_path: Path,
    *,
    missing_title: str,
    missing_message: str,
) -> HTMLResponse | FileResponse:
    """Serve a static HTML file when present, else return a small fallback page."""
    if file_path.exists():
        return FileResponse(
            file_path,
            headers={
                "Cache-Control": "no-store, max-age=0",
                "Pragma": "no-cache",
            },
        )
    return HTMLResponse(f"<h1>{missing_title}</h1><p>{missing_message}</p>")
