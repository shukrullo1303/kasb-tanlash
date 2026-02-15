from fastapi import APIRouter, Depends

from app.core.rbac import require_roles
from app.schemas.schemas import AIChatRequest

router = APIRouter(prefix="/ai", tags=["ai"])


BLOCKED_KEYWORDS = ["o'z joniga qasd", "suicide", "zo'ravonlik", "violence"]


def _is_high_risk(message: str) -> bool:
    lower = message.lower()
    return any(k in lower for k in BLOCKED_KEYWORDS)


@router.post(
    "/chat",
    dependencies=[Depends(require_roles("Oquvchi", "MaktabPsixolog", "Admin"))],
)
def ai_chat(payload: AIChatRequest):
    """
    AI-konsultantning juda soddalashtirilgan, etik rejimdagi stub versiyasi.
    Real loyiha: katta til modeli API bilan integratsiya qilinadi.
    """
    if _is_high_risk(payload.message):
        return {
            "reply": "Siz juda jiddiy mavzuga to'xtaldingiz. Iltimos, zudlik bilan ishonchli katta (ota-ona, psixolog yoki ishonch telefoniga) murojaat qiling.",
            "note": "Bu platforma diagnostika va yo'naltirish uchungina mo'ljallangan.",
        }

    if payload.lang == "ru":
        base = "Я помогу тебе подумать о будущем. Помни: результаты тестов — это подсказка, а не окончательный диагноз."
    elif payload.lang == "en":
        base = "I will help you reflect about your future. Remember: test results are guidance, not a final diagnosis."
    else:
        base = "Keling, kelajak rejalaringiz haqida birgalikda o'ylab ko'ramiz. Test natijalari bu faqat maslahat, yakuniy qaror esa sizniki."

    return {
        "reply": base,
        "advice": "Natijalaringizni maktab psixologi va ota-onangiz bilan birga muhokama qiling.",
    }

