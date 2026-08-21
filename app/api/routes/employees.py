from uuid import UUID

from fastapi import APIRouter, Depends, status, File, UploadFile, HTTPException
from sqlalchemy.orm import Session
from pathlib import Path

from app.api.deps import db_session, auth_session_from_request
from app.api.exceptions import service_exception_to_http_exception
from app.schemas.employee import EmployeeCreate, EmployeeRead, EmployeeUpdate
from app.services.employee import EmployeeService
from app.services.exceptions import ServiceError
from cv.face_recognition import FaceRecognitionService, FaceRecognitionError


router = APIRouter(prefix="/employees", tags=["employees"])


@router.get("", response_model=list[EmployeeRead])
def list_employees(
    offset: int = 0,
    limit: int = 100,
    session: Session = Depends(db_session),
) -> list[EmployeeRead]:
    service = EmployeeService(session)
    return service.list_employees(offset=offset, limit=limit)


@router.get("/{employee_id}", response_model=EmployeeRead)
def get_employee(employee_id: UUID, session: Session = Depends(db_session)) -> EmployeeRead:
    service = EmployeeService(session)
    try:
        return service.get_employee(employee_id)
    except ServiceError as exc:
        raise service_exception_to_http_exception(exc) from exc


@router.post("", response_model=EmployeeRead, status_code=status.HTTP_201_CREATED)
def create_employee(employee_in: EmployeeCreate, session: Session = Depends(db_session)) -> EmployeeRead:
    service = EmployeeService(session)
    try:
        return service.create_employee(employee_in.model_dump(exclude_none=True, exclude={"id", "created_at", "updated_at"}))
    except ServiceError as exc:
        raise service_exception_to_http_exception(exc) from exc


import shutil

@router.put("/{employee_id}", response_model=EmployeeRead)
def update_employee(
    employee_id: UUID,
    employee_in: EmployeeUpdate,
    session: Session = Depends(db_session),
) -> EmployeeRead:
    service = EmployeeService(session)
    try:
        return service.update_employee(employee_id, employee_in.model_dump(exclude_none=True, exclude={"id", "created_at", "updated_at"}))
    except ServiceError as exc:
        raise service_exception_to_http_exception(exc) from exc


@router.post("/{employee_id}/face", response_model=EmployeeRead)
def upload_employee_face(
    employee_id: UUID,
    file: UploadFile = File(...),
    session: Session = Depends(db_session),
    auth=Depends(auth_session_from_request),
) -> EmployeeRead:
    service = EmployeeService(session)
    try:
        if auth.role == "employee" and auth.employee_id != employee_id:
            raise HTTPException(status_code=403, detail="You can only register your own face")
        service.get_employee(employee_id)
        
        faces_dir = Path("data/faces")
        faces_dir.mkdir(parents=True, exist_ok=True)
        
        file_path = faces_dir / f"{employee_id}.jpg"
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        return service.update_employee(employee_id, {"face_embedding_path": str(file_path)})
    except ServiceError as exc:
        raise service_exception_to_http_exception(exc) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@router.post("/{employee_id}/capture-face", response_model=EmployeeRead)
def capture_employee_face(
    employee_id: UUID,
    session: Session = Depends(db_session),
    auth=Depends(auth_session_from_request),
) -> EmployeeRead:
    service = EmployeeService(session)
    try:
        if auth.role == "employee" and auth.employee_id != employee_id:
            raise HTTPException(status_code=403, detail="You can only register your own face")
        service.get_employee(employee_id)
        
        faces_dir = Path("data/faces")
        faces_dir.mkdir(parents=True, exist_ok=True)
        output_path = faces_dir / f"{employee_id}.jpg"
        
        rec_service = FaceRecognitionService()
        rec_service.capture_employee_face(output_path)
        
        return service.update_employee(employee_id, {"face_embedding_path": str(output_path)})
    except FaceRecognitionError as exc:
        raise HTTPException(status_code=400, detail=f"Webcam capture failed: {exc}")
    except ServiceError as exc:
        raise service_exception_to_http_exception(exc) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
