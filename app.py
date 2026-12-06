from datetime import date
import streamlit as st
from src.analyzer import GestorFinanciero

# Configuración general de la página web
st.set_page_config(page_title="FinanPulse IA", page_icon="📊", layout="wide")

st.title("📊 FinanPulse IA — Analizador de Gastos")
st.caption("Arquitectura POO + Pandas + Streamlit")

# Instanciamos el gestor (carga movimientos.csv y crea los objetos Transaccion)
gestor = GestorFinanciero()

# --- BARRA LATERAL: FORMULARIO PARA NUEVOS GASTOS ---
st.sidebar.header("➕ Registrar nuevo gasto")
with st.sidebar.form("form_gasto", clear_on_submit=True):
    fecha = st.date_input("Fecha", value=date.today())
    descripcion = st.text_input("Descripción", placeholder="Ej: Salchipapa, Uber, Netflix...")
    categoria = st.selectbox(
        "Categoría",
        ["Comida", "Transporte", "Servicios", "Ocio", "Estudio", "Tecnologia", "Otros"]
    )
    tipo = st.radio("Tipo de gasto", ["Variable", "Fijo"], horizontal=True)
    monto = st.number_input("Monto ($ COP)", min_value=0.0, step=1000.0, format="%.0f")

    enviado = st.form_submit_button("Guardar movimiento")

    if enviado:
        if not descripcion.strip():
            st.sidebar.error("Escribe una descripción para el gasto.")
        else:
            try:
                # Aquí actúa el encapsulamiento de POO: si monto <= 0, lanza ValueError
                gestor.agregar_movimiento(str(fecha), descripcion, categoria, tipo, monto)
                st.sidebar.success("¡Gasto guardado en movimientos.csv!")
                st.rerun()
            except ValueError as error:
                st.sidebar.error(f"Validación POO: {error}")

# --- PANEL PRINCIPAL: MÉTRICAS Y GRÁFICAS ---
resumen = gestor.obtener_resumen()

col1, col2, col3 = st.columns(3)
col1.metric("💰 Total Gastado", f"${resumen['total']:,.0f}")
col2.metric("📌 Gastos Fijos", f"${resumen['total_fijo']:,.0f}")
col3.metric("🎯 Gastos Variables", f"${resumen['total_variable']:,.0f}")

st.divider()

izq, der = st.columns([3, 2])

with izq:
    st.subheader("Gasto por Categoría")
    st.bar_chart(resumen["por_categoria"])

with der:
    st.subheader("⚠️ Alertas del Motor POO")
    if resumen["alertas"]:
        for alerta in resumen["alertas"]:
            st.warning(alerta)
    else:
        st.success("Sin gastos variables críticos detectados.")

st.divider()

# --- TABLA DE MOVIMIENTOS CON POLIMORFISMO ---
st.subheader("Historial de Movimientos")
tabla_vista = gestor.df.copy()
tabla_vista["Análisis POO"] = [t.evaluar_impacto() for t in gestor.transacciones]
st.dataframe(tabla_vista, hide_index=True)