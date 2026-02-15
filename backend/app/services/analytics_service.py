import pandas as pd
from scipy import stats


def t_test(group_a, group_b):
    t, p = stats.ttest_ind(group_a, group_b, equal_var=False, nan_policy="omit")
    return {"t": float(t), "p": float(p)}


def pearson_r(x, y):
    r, p = stats.pearsonr(x, y)
    return {"r": float(r), "p": float(p)}


def factor_analysis_stub(df: pd.DataFrame):
    # Real loyiha: factor_analyzer yoki sklearn PCA
    return {"note": "FA uchun alohida modul (factor_analyzer/PCA) qo'shiladi."}

