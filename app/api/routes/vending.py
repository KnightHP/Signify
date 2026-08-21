from uuid import UUID
import shutil
from pathlib import Path

from fastapi import APIRouter, Depends, status, File, UploadFile, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.deps import db_session
from app.api.exceptions import service_exception_to_http_exception
from app.schemas.transaction import TransactionRead
from app.schemas.employee import EmployeeRead
from app.services.exceptions import ServiceError
from app.services.vending import VendingService
from app.services.employee import EmployeeService
from cv.face_recognition import FaceRecognitionService, FaceRecognitionError


class AssetRequest(BaseModel):
    asset_id: UUID
    quantity: int = Field(default=1, ge=1)


class CheckoutRequest(BaseModel):
    employee_id: UUID
    assets: list[AssetRequest]


router = APIRouter(prefix="/vending", tags=["vending"])


@router.post("/checkout", response_model=TransactionRead, status_code=status.HTTP_201_CREATED)
def checkout(request: CheckoutRequest, session: Session = Depends(db_session)) -> TransactionRead:
    service = VendingService(session)
    try:
        return service.process_checkout(
            employee_id=request.employee_id,
            asset_requests=[item.model_dump() for item in request.assets],
        )
    except ServiceError as exc:
        raise service_exception_to_http_exception(exc) from exc


@router.post("/identify", response_model=EmployeeRead)
def identify_employee_face(
    file: UploadFile = File(...),
    session: Session = Depends(db_session),
) -> EmployeeRead:
    temp_dir = Path("data/temp")
    temp_dir.mkdir(parents=True, exist_ok=True)
    temp_file_path = temp_dir / "identify_upload.jpg"
    
    try:
        with temp_file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        employee_service = EmployeeService(session)
        employees = employee_service.list_employees(limit=1000)
        
        rec_service = FaceRecognitionService(enforce_detection=True)
        
        for emp in employees:
            if emp.face_embedding_path and emp.is_active:
                ref_path = Path(emp.face_embedding_path)
                if ref_path.exists():
                    try:
                        result = rec_service.verify_against_reference(temp_file_path, ref_path)
                        if result.verified:
                            return emp
                    except FaceRecognitionError:
                        continue
                        
        raise HTTPException(status_code=401, detail="Employee face not recognized")
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    finally:
        if temp_file_path.exists():
            temp_file_path.unlink()


@router.post("/identify-local", response_model=EmployeeRead)
def identify_employee_face_local(
    session: Session = Depends(db_session),
) -> EmployeeRead:
    temp_dir = Path("data/temp")
    temp_dir.mkdir(parents=True, exist_ok=True)
    temp_file_path = temp_dir / "identify_local.jpg"
    
    try:
        rec_service = FaceRecognitionService(enforce_detection=True)
        rec_service.capture_employee_face(temp_file_path)
            
        employee_service = EmployeeService(session)
        employees = employee_service.list_employees(limit=1000)
        
        for emp in employees:
            if emp.face_embedding_path and emp.is_active:
                ref_path = Path(emp.face_embedding_path)
                if ref_path.exists():
                    try:
                        result = rec_service.verify_against_reference(temp_file_path, ref_path)
                        if result.verified:
                            return emp
                    except FaceRecognitionError:
                        continue
                        
        raise HTTPException(status_code=401, detail="Employee face not recognized")
    except FaceRecognitionError as exc:
        raise HTTPException(status_code=400, detail=f"Webcam capture failed: {exc}")
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
    finally:
        if temp_file_path.exists():
            temp_file_path.unlink()
