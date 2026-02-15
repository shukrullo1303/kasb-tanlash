import pandas as pd
import pyreadstat


def export_spss(df: pd.DataFrame, path: str) -> str:
    """
    DF: sessions+scores qo'shilgan dataset.
    """
    pyreadstat.write_sav(df, path)
    return path

