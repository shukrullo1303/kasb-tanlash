from typing import Dict

import joblib
import numpy as np


class CareerML:
    def __init__(self, path: str = "model.joblib"):
        # Real loyiha: fayl mavjudligini tekshirish, fallback va hokazo
        self.model = joblib.load(path)

    def predict_risk(self, features: Dict[str, float]) -> float:
        keys = sorted(features.keys())
        x = np.array([[features[k] for k in keys]])
        prob = self.model.predict_proba(x)[0, 1]
        return float(prob)

