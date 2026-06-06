# Simulación Michaelis-Menten con inhibición

Este paquete contiene dos conversiones de la aplicación original:

1. `streamlit_app.py`: versión recomendada para desplegar en Streamlit Community Cloud. Usa Streamlit + Plotly.
2. `dash_app.py`: versión equivalente usando Dash + Plotly. No se despliega directamente en Streamlit Cloud.

## Despliegue en Streamlit Community Cloud

Sube estos archivos a un repositorio de GitHub:

- `streamlit_app.py`
- `requirements.txt`

En Streamlit Community Cloud, selecciona `streamlit_app.py` como archivo principal.

## Ejecución local de la versión Streamlit

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

## Ejecución local de la versión Dash

```bash
pip install -r requirements_dash.txt
python dash_app.py
```

## Nota sobre Dash y Streamlit

Dash y Streamlit son frameworks diferentes. Plotly funciona bien en ambos, pero una app Dash no se puede subir como tal a Streamlit Community Cloud. Para Streamlit Cloud conviene usar `streamlit_app.py`.
