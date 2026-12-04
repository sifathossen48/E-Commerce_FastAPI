from fastapi import APIRouter
from fastapi.responses import HTMLResponse

from app.admin_panel.template import ADMIN_PANEL_HTML

router = APIRouter(tags=["Admin UI"])


@router.get("/admin", response_class=HTMLResponse, summary="Browser Admin Panel")
@router.get("/admin/", response_class=HTMLResponse, include_in_schema=False)
def admin_panel_page() -> HTMLResponse:
    """Serve the browser-based E-Commerce Admin Panel."""
    return HTMLResponse(content=ADMIN_PANEL_HTML)
