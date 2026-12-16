from fastapi import APIRouter
from app.api.v1.ai_systems import router as ai_systems_router
from app.api.v1.assessments import router as assessments_router
from app.api.v1.controls import router as controls_router
from app.api.v1.organizations import router as organizations_router

api_router = APIRouter()
api_router.include_router(organizations_router)
api_router.include_router(ai_systems_router)
api_router.include_router(assessments_router)
api_router.include_router(controls_router)