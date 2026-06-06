"""
Aplicación Streamlit + Plotly:
Simulación de dos curvas de Michaelis-Menten con inhibición competitiva y no competitiva.

Ejecución local:
    pip install -r requirements.txt
    streamlit run streamlit_app.py

Despliegue en Streamlit Community Cloud:
    - Sube streamlit_app.py y requirements.txt a un repositorio de GitHub.
    - En Streamlit Cloud, selecciona streamlit_app.py como archivo principal.
"""

from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
import streamlit as st


# -----------------------------------------------------------------------------
# Modelo cinético
# -----------------------------------------------------------------------------

def michaelis_menten(S: np.ndarray, Vmax: float, Km: float) -> np.ndarray:
    """Velocidad v = (Vmax * [S]) / (Km + [S])."""
    S = np.asarray(S, dtype=float)
    Km = max(float(Km), 1e-12)
    return (float(Vmax) * S) / (Km + S)


def apply_inhibition(
    Vmax: float,
    Km: float,
    inhib_type: str,
    I: float,
    Ki: float,
) -> tuple[float, float, float]:
    """Calcula los parámetros efectivos bajo inhibición clásica pura.

    Tipos de inhibición aceptados:
      - ninguno
      - competitivo
      - no competitivo

    Modelo:
      - Competitiva:    Km_eff = Km * (1 + I/Ki);   Vmax_eff = Vmax
      - No competitiva: Km_eff = Km;                 Vmax_eff = Vmax / (1 + I/Ki)
    """
    Ki = max(float(Ki), 1e-12)
    alpha = 1.0 + max(float(I), 0.0) / Ki
    inhib_type = inhib_type.lower()

    if inhib_type == "competitivo":
        Km_eff = float(Km) * alpha
        Vmax_eff = float(Vmax)
    elif inhib_type == "no competitivo":
        Km_eff = float(Km)
        Vmax_eff = float(Vmax) / alpha
    else:
        Km_eff = float(Km)
        Vmax_eff = float(Vmax)

    return Vmax_eff, Km_eff, alpha


def build_curves(params: dict[str, float | str | bool]) -> dict[str, object]:
    """Genera el eje de sustrato y las dos curvas simuladas."""
    Smax = float(params["Smax"])
    npts = int(params["npts"])
    S = np.linspace(1e-6, Smax, npts)

    VmaxA_eff, KmA_eff, alphaA = apply_inhibition(
        Vmax=float(params["VmaxA"]),
        Km=float(params["KmA"]),
        inhib_type=str(params["inhA_type"]),
        I=float(params["IA"]),
        Ki=float(params["KiA"]),
    )
    VmaxB_eff, KmB_eff, alphaB = apply_inhibition(
        Vmax=float(params["VmaxB"]),
        Km=float(params["KmB"]),
        inhib_type=str(params["inhB_type"]),
        I=float(params["IB"]),
        Ki=float(params["KiB"]),
    )

    return {
        "S": S,
        "A": {
            "Km": float(params["KmA"]),
            "Vmax": float(params["VmaxA"]),
            "Km_eff": KmA_eff,
            "Vmax_eff": VmaxA_eff,
            "I": float(params["IA"]),
            "Ki": float(params["KiA"]),
            "alpha": alphaA,
            "type": str(params["inhA_type"]),
            "v": michaelis_menten(S, VmaxA_eff, KmA_eff),
        },
        "B": {
            "Km": float(params["KmB"]),
            "Vmax": float(params["VmaxB"]),
            "Km_eff": KmB_eff,
            "Vmax_eff": VmaxB_eff,
            "I": float(params["IB"]),
            "Ki": float(params["KiB"]),
            "alpha": alphaB,
            "type": str(params["inhB_type"]),
            "v": michaelis_menten(S, VmaxB_eff, KmB_eff),
        },
    }


def inhibition_tag(curve: dict[str, object]) -> str:
    """Texto breve para la leyenda."""
    inhib_type = str(curve["type"])
    if inhib_type == "ninguno":
        return "sin inhibidor"
    if inhib_type == "competitivo":
        return f"competitivo (I={float(curve['I']):.2g}, Ki={float(curve['Ki']):.2g})"
    return f"no competitivo (I={float(curve['I']):.2g}, Ki={float(curve['Ki']):.2g})"


def add_km_guides(
    fig: go.Figure,
    curve: dict[str, object],
    label: str,
    dash: str,
    annotation_y_shift: float,
) -> None:
    """Añade líneas guía de Km efectivo y Vmax_eff/2 a la figura Plotly."""
    x = float(curve["Km_eff"])
    y = float(curve["Vmax_eff"]) / 2.0

    fig.add_hline(
        y=y,
        line_dash=dash,
        line_width=1.2,
        annotation_text=f"Vmax_eff/2 {label}",
        annotation_position="top right",
    )
    fig.add_vline(
        x=x,
        line_dash=dash,
        line_width=1.2,
        annotation_text=f"Km_eff {label}",
        annotation_position="top",
    )
    fig.add_trace(
        go.Scatter(
            x=[x],
            y=[y],
            mode="markers+text",
            text=[f"Km {label}"],
            textposition="top center" if annotation_y_shift >= 1 else "bottom center",
            name=f"Punto Km {label}",
            hovertemplate=(
                f"Curva {label}<br>"
                "[S] = %{x:.4g}<br>"
                "v = %{y:.4g}<extra></extra>"
            ),
            showlegend=False,
        )
    )


def make_figure(
    data: dict[str, object],
    showA: bool,
    showB: bool,
    grid: bool,
) -> go.Figure:
    """Construye la figura interactiva con Plotly."""
    S = data["S"]
    A = data["A"]
    B = data["B"]

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=S,
            y=A["v"],
            mode="lines",
            name=(
                f"Curva A: {inhibition_tag(A)} — "
                f"Km_eff={float(A['Km_eff']):.3g}, "
                f"Vmax_eff={float(A['Vmax_eff']):.3g}"
            ),
            hovertemplate="[S] = %{x:.4g}<br>v = %{y:.4g}<extra>Curva A</extra>",
        )
    )

    fig.add_trace(
        go.Scatter(
            x=S,
            y=B["v"],
            mode="lines",
            name=(
                f"Curva B: {inhibition_tag(B)} — "
                f"Km_eff={float(B['Km_eff']):.3g}, "
                f"Vmax_eff={float(B['Vmax_eff']):.3g}"
            ),
            hovertemplate="[S] = %{x:.4g}<br>v = %{y:.4g}<extra>Curva B</extra>",
        )
    )

    if showA:
        add_km_guides(fig, A, "A", dash="dash", annotation_y_shift=1.05)
    if showB:
        add_km_guides(fig, B, "B", dash="dot", annotation_y_shift=0.90)

    x_candidates = [float(S[-1])]
    if showA:
        x_candidates.append(float(A["Km_eff"]))
    if showB:
        x_candidates.append(float(B["Km_eff"]))
    x_max = max(x_candidates) * 1.08

    y_candidates = [float(A["Vmax_eff"]), float(B["Vmax_eff"])]
    y_max = max(y_candidates) * 1.12

    fig.update_layout(
        title="Michaelis-Menten: dos curvas con inhibición y guías de Km efectivo",
        xaxis_title="[S] (concentración de sustrato)",
        yaxis_title="v (velocidad de reacción)",
        legend_title="Curvas",
        height=620,
        margin=dict(l=30, r=30, t=80, b=30),
        hovermode="x unified",
    )
    fig.update_xaxes(range=[0, x_max], showgrid=grid, zeroline=True)
    fig.update_yaxes(range=[0, y_max], showgrid=grid, zeroline=True)

    return fig


def summary_text(label: str, curve: dict[str, object]) -> str:
    """Resumen textual de los parámetros base y efectivos."""
    return (
        f"Base: Km {label} = {float(curve['Km']):.4g}; "
        f"Vmax {label} = {float(curve['Vmax']):.4g}.\n\n"
        f"Inhibición: {curve['type']}. α = {float(curve['alpha']):.4g}.\n\n"
        f"Efectivos: Km_eff = {float(curve['Km_eff']):.4g}; "
        f"Vmax_eff = {float(curve['Vmax_eff']):.4g}; "
        f"Vmax_eff/2 = {float(curve['Vmax_eff']) / 2:.4g}.\n\n"
        f"Punto: ([S] = Km_eff = {float(curve['Km_eff']):.4g}, "
        f"v = {float(curve['Vmax_eff']) / 2:.4g})."
    )


# -----------------------------------------------------------------------------
# Interfaz Streamlit
# -----------------------------------------------------------------------------

st.set_page_config(
    page_title="Michaelis-Menten con inhibición",
    page_icon="🧪",
    layout="wide",
)

st.title("Simulación Michaelis-Menten: dos curvas con inhibición")
st.markdown(
    "Ajusta **Km** y **Vmax** para cada curva y aplica, opcionalmente, "
    "inhibición competitiva o no competitiva. La gráfica muestra las curvas y "
    "las guías del **Km efectivo** y de **Vmax_eff/2**."
)

with st.sidebar:
    st.header("Parámetros")

    st.subheader("Curva A")
    KmA = st.slider("Km A", min_value=0.1, max_value=10.0, value=2.0, step=0.1)
    VmaxA = st.slider("Vmax A", min_value=0.1, max_value=20.0, value=8.0, step=0.1)
    inhA_type = st.radio(
        "Inhibición A",
        options=["ninguno", "competitivo", "no competitivo"],
        format_func=lambda x: {
            "ninguno": "Ninguno",
            "competitivo": "Competitivo",
            "no competitivo": "No competitivo",
        }[x],
        horizontal=False,
    )
    IA = st.slider("[I] A (concentración del inhibidor)", 0.0, 100.0, 0.0, 0.1)
    KiA = st.slider("Ki A", 0.01, 100.0, 10.0, 0.01)
    showA = st.checkbox("Mostrar guías de Km para A", value=True)

    st.divider()

    st.subheader("Curva B")
    KmB = st.slider("Km B", min_value=0.1, max_value=10.0, value=2.0, step=0.1)
    VmaxB = st.slider("Vmax B", min_value=0.1, max_value=20.0, value=5.0, step=0.1)
    inhB_type = st.radio(
        "Inhibición B",
        options=["ninguno", "competitivo", "no competitivo"],
        format_func=lambda x: {
            "ninguno": "Ninguno",
            "competitivo": "Competitivo",
            "no competitivo": "No competitivo",
        }[x],
        horizontal=False,
    )
    IB = st.slider("[I] B (concentración del inhibidor)", 0.0, 100.0, 0.0, 0.1)
    KiB = st.slider("Ki B", 0.01, 100.0, 10.0, 0.01)
    showB = st.checkbox("Mostrar guías de Km para B", value=True)

    st.divider()

    st.subheader("Opciones de simulación")
    Smax = st.slider("Rango máximo de sustrato [S]", 0.5, 100.0, 20.0, 0.5)
    npts = st.slider("Número de puntos", 50, 2000, 500, 50)
    grid = st.checkbox("Mostrar rejilla", value=True)

params = {
    "KmA": KmA,
    "VmaxA": VmaxA,
    "inhA_type": inhA_type,
    "IA": IA,
    "KiA": KiA,
    "showA": showA,
    "KmB": KmB,
    "VmaxB": VmaxB,
    "inhB_type": inhB_type,
    "IB": IB,
    "KiB": KiB,
    "showB": showB,
    "Smax": Smax,
    "npts": npts,
    "grid": grid,
}

curves = build_curves(params)
fig = make_figure(curves, showA=showA, showB=showB, grid=grid)
st.plotly_chart(fig, use_container_width=True)

col_a, col_b = st.columns(2)
with col_a:
    st.subheader("Resumen Curva A")
    st.info(summary_text("A", curves["A"]))

with col_b:
    st.subheader("Resumen Curva B")
    st.info(summary_text("B", curves["B"]))
