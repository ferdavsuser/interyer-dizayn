from typing import List, Optional
from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel, Field
import os
import uuid

app = FastAPI(title="Interior Designer Portfolio API")

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


class ProjectCreate(BaseModel):
    title: str = Field(..., min_length=2, max_length=150)
    category: str = Field(..., examples=["residential", "commercial", "office"])
    location: Optional[str] = None
    area_sqm: Optional[float] = Field(None, gt=0)
    description: str
    image_urls: List[str] = []


class Project(ProjectCreate):
    id: str


class InquiryCreate(BaseModel):
    client_name: str = Field(..., min_length=2)
    contact: str = Field(..., min_length=5)
    project_type: str
    message: str


class Inquiry(InquiryCreate):
    id: str


projects_db: List[Project] = []
inquiries_db: List[Inquiry] = []


@app.get("/projects", response_model=List[Project])
def list_projects(category: Optional[str] = None):
    if category:
        return [p for p in projects_db if p.category.lower() == category.lower()]
    return projects_db


@app.post("/projects", response_model=Project, status_code=201)
def create_project(project: ProjectCreate):
    new_project = Project(id=str(uuid.uuid4()), **project.model_dump())
    projects_db.append(new_project)
    return new_project


@app.post("/upload-image")
async def upload_image(file: UploadFile = File(...)):
    allowed_types = {"image/jpeg", "image/png", "image/webp"}
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="Faqat JPEG, PNG yoki WEBP rasm yuklash mumkin")

    ext = os.path.splitext(file.filename or "")[1].lower() or ".jpg"
    filename = f"{uuid.uuid4()}{ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)

    content = await file.read()
    with open(filepath, "wb") as f:
        f.write(content)

    return {"filename": filename, "url": f"/uploads/{filename}"}


@app.post("/inquiries", response_model=Inquiry, status_code=201)
def create_inquiry(inquiry: InquiryCreate):
    new_inquiry = Inquiry(id=str(uuid.uuid4()), **inquiry.model_dump())
    inquiries_db.append(new_inquiry)
    return new_inquiry