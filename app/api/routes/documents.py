from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from app.services.document_service import document_service
from app.core.security import get_current_user
from fastapi import Depends
from app.services.thread_service import thread_service

router = APIRouter()


@router.post("/upload")
async def upload_document(file: UploadFile = File(...),
                           thread_id: str = Form(...),
                            current_user = Depends(get_current_user),
                           ):
    print("current_user:", current_user, type(current_user))

    if not thread_service.is_thread_owned_by_user(thread_id, current_user):
        raise HTTPException(status_code=403, detail="Unauthorized thread access")
    if not file.filename.endswith(".pdf"):
        raise HTTPException(400, "Only PDF files allowed")

    file_bytes = await file.read()
    result = await document_service.ingest_pdf(
        file_bytes=file_bytes,user_id=current_user, thread_id=thread_id, filename=file.filename
    )

    return {"message": "Document uploaded successfully", "data": result}
