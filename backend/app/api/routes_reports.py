from fastapi import APIRouter, Response
from pydantic import BaseModel
from app.reports.exporter import export_docx, export_pdf

router = APIRouter()


class ExportRequest(BaseModel):
    markdown: str
    filename: str = "report"


@router.post("/export/docx")
def export_docx_endpoint(req: ExportRequest):
    try:
        data = export_docx(req.markdown)
    except Exception as e:
        return Response(
            content=f'{{"error": "{e}"}}',
            status_code=500,
            media_type="application/json",
        )
    headers = {"Content-Disposition": f'attachment; filename="{req.filename}.docx"'}
    return Response(
        content=data,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers=headers,
    )


@router.post("/export/pdf")
def export_pdf_endpoint(req: ExportRequest):
    try:
        data = export_pdf(req.markdown)
    except Exception as e:
        return Response(
            content=f'{{"error": "{e}"}}',
            status_code=500,
            media_type="application/json",
        )
    headers = {"Content-Disposition": f'attachment; filename="{req.filename}.pdf"'}
    return Response(
        content=data,
        media_type="application/pdf",
        headers=headers,
    )