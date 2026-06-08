from typing import Any, Dict, List
import pandas as pd
import plotly.express as px
import plotly.io as pio


def generate_summary(df: pd.DataFrame) -> Dict[str, Any]:
    summary = {
        "rows": len(df),
        "columns": len(df.columns),
        "column_names": df.columns.tolist(),
        "missing_counts": df.isna().sum().to_dict(),
        "dtypes": df.dtypes.astype(str).to_dict(),
        "top_values": {
            col: df[col].value_counts(dropna=False).head(5).to_dict()
            for col in df.columns if df[col].dtype == object or df[col].nunique() <= 20
        },
    }
    return summary


def generate_correlations(df: pd.DataFrame) -> Dict[str, Any]:
    numeric = df.select_dtypes(include=["number"])
    if numeric.shape[1] < 2:
        return {"correlation_matrix": {}}
    corr = numeric.corr().round(3)
    return {"correlation_matrix": corr.to_dict()}


def build_chart_htmls(df: pd.DataFrame) -> List[str]:
    charts: List[str] = []
    if df.empty:
        return charts

    numeric_columns = df.select_dtypes(include=["number"]).columns.tolist()
    category_columns = df.select_dtypes(include=["category", "object"]).columns.tolist()

    if len(numeric_columns) > 0:
        counts = df[numeric_columns].count().to_dict()
        fig = px.bar(x=list(counts.keys()), y=list(counts.values()), title="Numeric column counts")
        charts.append(pio.to_html(fig, full_html=False, include_plotlyjs="cdn"))

    for column in numeric_columns[:3]:
        fig = px.histogram(df, x=column, nbins=20, title=f"Distribution: {column}")
        charts.append(pio.to_html(fig, full_html=False, include_plotlyjs=False))

    if len(numeric_columns) >= 2:
        fig = px.scatter_matrix(df[numeric_columns[:4]], title="Scatter matrix for numeric features")
        charts.append(pio.to_html(fig, full_html=False, include_plotlyjs=False))

    if len(category_columns) > 0:
        for column in category_columns[:2]:
            top_counts = df[column].value_counts().nlargest(5)
            fig = px.pie(names=top_counts.index.astype(str), values=top_counts.values, title=f"Top categories: {column}")
            charts.append(pio.to_html(fig, full_html=False, include_plotlyjs=False))
    return charts
