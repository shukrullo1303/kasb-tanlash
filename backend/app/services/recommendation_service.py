from typing import Dict, List, Tuple


def rule_based_reco(scores: Dict[str, float]) -> List[Tuple[str, str]]:
    """
    Sodda, shaffof qoidaviy tavsiya.
    """
    reco: List[Tuple[str, str]] = []
    if scores.get("INFO", 0) > 7 and scores.get("HOLLAND_I", 0) > 6:
        reco.append(
            (
                "Data/IT/Analitika",
                "Axborot bilan ishlash va intellektual (Investigative) tip yuqori.",
            )
        )
    if scores.get("HUMAN", 0) > 7 and scores.get("HOLLAND_S", 0) > 6:
        reco.append(
            (
                "Pedagogika/Psixologiya",
                "Odamlar bilan ishlashga moyillik va ijtimoiy (Social) tip yuqori.",
            )
        )
    if scores.get("PRACTICAL", 0) > 7 and scores.get("HOLLAND_R", 0) > 6:
        reco.append(
            (
                "Muhandislik/Hunarmandchilik",
                "Amaliy faoliyat va realistik (Realistic) tip yuqori.",
            )
        )
    return reco[:10]

