from fastapi import APIRouter, Depends

from app.core.rbac import require_roles
from app.schemas.schemas import AnalyticsRequest, CorrelationRequest
from app.services.analytics_service import pearson_r, t_test

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.post("/t-test", dependencies=[Depends(require_roles("Admin", "IlmiyRahbar"))])
def t_test_endpoint(payload: AnalyticsRequest):
    return t_test(payload.group_a, payload.group_b)


@router.post(
    "/correlation", dependencies=[Depends(require_roles("Admin", "IlmiyRahbar"))]
)
def correlation_endpoint(payload: CorrelationRequest):
    return pearson_r(payload.x, payload.y)

