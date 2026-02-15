from typing import Any, Dict, List


BLOCKED_KEYWORDS = ["o'z joniga qasd", "suicide", "zo'ravonlik", "violence"]


def is_high_risk_message(message: str) -> bool:
    lower = message.lower()
    return any(k in lower for k in BLOCKED_KEYWORDS)


def build_safe_context(
    scores: Dict[str, float] | None = None,
    recommendations: List[Dict[str, Any]] | None = None,
) -> str:
    """
    PII (ism, telefon, manzil) ni yubormasdan, faqat shkalalar va
    yo'nalishlar haqida qisqa matnli kontekst tayyorlaydi.
    """
    parts: list[str] = []
    if scores:
        top_scales = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:5]
        txt = ", ".join(f"{k}={round(v, 2)}" for k, v in top_scales)
        parts.append(f"Psixometrik shkalalar (anonim): {txt}.")
    if recommendations:
        rec_txt = ", ".join(r.get("direction", "") for r in recommendations[:5])
        if rec_txt:
            parts.append(f"Tavsiya etilgan yo'nalishlar: {rec_txt}.")
    return " ".join(parts)


def ai_counselor_stub(message: str, lang: str = "uz", context: str = "") -> Dict[str, str]:
    """
    Hozircha stub – real loyiha uchun bu joyda LLM API chaqiriladi.
    """
    if lang == "ru":
        base = (
            "Давай спокойно подумаем о твоём будущем. "
            "Результаты тестов — это подсказка, а не окончательный диагноз."
        )
        advice = (
            "Сопоставь свои интересы, способности и ценности. "
            "Обсуди результаты с школьным психологом и родителями."
        )
    elif lang == "en":
        base = (
            "Let's calmly think about your future. "
            "Test results are guidance, not a final diagnosis."
        )
        advice = (
            "Match your interests, strengths, and values. "
            "Discuss the results with your school psychologist and parents."
        )
    else:
        base = (
            "Keling, kelajak rejalaringiz haqida xotirjam o'ylab ko'ramiz. "
            "Test natijalari bu faqat maslahat, yakuniy qaror esa sizniki."
        )
        advice = (
            "Qiziqishlaringizni, kuchli tomonlaringizni va qadriyatlaringizni solishtiring. "
            "Natijalarni maktab psixologi va ota-onangiz bilan muhokama qiling."
        )

    if context:
        base = base + " " + context

    return {"reply": base, "advice": advice}

