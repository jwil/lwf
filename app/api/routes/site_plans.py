from fastapi import APIRouter, Depends

from app.dependencies import get_site_plan_service
from app.models.site_plan_models import SitePlanRequest, SitePlanResponse
from app.services.site_plan_service import SitePlanService

router = APIRouter(prefix="/v1/site-plan", tags=["site-plan"])


@router.post("/generate", response_model=SitePlanResponse)
async def generate_site_plan(
    request: SitePlanRequest,
    service: SitePlanService = Depends(get_site_plan_service),
) -> SitePlanResponse:
    return await service.generate(request)
