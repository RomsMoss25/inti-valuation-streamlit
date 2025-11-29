import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# ==============================
# CONFIG GENERAL
# ==============================
st.set_page_config(
    page_title="Valoración Droguería INTI",
    page_icon="💊",
    layout="wide"
)

st.title("💊 Valoración Droguería INTI S.A.")
st.caption("Dashboard interactivo de valoración – Romina Ríos, Camila Tiñini, Nicole Cespedes")

# ==============================
# DATOS BASE (ajusta si cambiaste algo en el Excel)
# ==============================

# Años
years_hist = np.array([2019, 2020, 2021, 2022, 2023, 2024])
years_proj = np.array([2025, 2026, 2027, 2028, 2029,
                       2030, 2031, 2032, 2033, 2034, 2035])
years_all = np.concatenate([years_hist, years_proj])

# Ventas
ventas_hist = np.array([
    726_478_556.0, 718_318_478.0, 743_401_376.0,
    770_926_861.0, 763_452_443.0, 805_678_961.0
])
ventas_proj = np.array([
    822_812_132.4316944, 840_309_649.4371437, 858_179_260.009628,
    876_428_876.90743,   895_066_581.15765,   914_100_625.634523,
    933_539_438.713837,  953_391_628.005065,  973_665_984.162856,
    994_371_484.7795857, 1_015_517_298.3606818
])
ventas_all = np.concatenate([ventas_hist, ventas_proj])

# EBITDA
ebitda_hist = np.array([
    20_492_456.0, 46_115_979.0, 88_971_582.0,
    79_765_686.0, 56_088_650.0, 76_651_599.0
])
ebitda_proj = np.array([
    79_038_815.78, 80_719_616.26, 82_436_159.81,
    84_189_206.52, 85_979_532.67, 87_807_931.01,
    89_675_211.16, 91_582_199.97, 93_529_741.87,
    95_518_699.23, 97_549_952.78
])
ebitda_all = np.concatenate([ebitda_hist, ebitda_proj])

# Utilidad neta
unet_hist = np.array([
    4_123_021.0, 3_666_417.0, 7_767_279.0,
    8_409_230.0, 9_552_664.0, 12_474_329.0
])
unet_proj = np.array([
    8_246_116.22, 8_421_474.06, 8_600_560.97,
    8_783_456.26, 8_970_240.91, 9_160_997.63,
    9_355_810.88, 9_554_766.94, 9_757_953.91,
    9_965_461.74, 10_177_382.34
])
unet_all = np.concatenate([unet_hist, unet_proj])

# Balance
assets_hist = np.array([
    848_622_665.0, 888_397_620.0, 975_434_582.0,
    1_040_931_787.0, 1_140_127_258.0, 1_202_044_367.0
])
equity_hist = np.array([
    518_802_243.0, 559_501_104.0, 656_504_598.0,
    724_295_143.0, 747_410_555.0, 783_799_303.0
])

# WACC, g y EV (sacados de tu hoja WACC / resumen)
wacc_base = 0.1783         # 17.83%
g_base = 0.0494            # 4.94% aprox.
ev_bs_base = 295_695_388.21
ev_usd_686_base = 43_104_284.00
ev_usd_1056_base = 28_001_457.22

# FCF proyectado (base case)
fcf_proj = np.array([
    222_765_427,
    27_381_515,
    26_554_153,
    27_342_837,
    27_455_231,
    27_666_498,
    27_462_927,
    27_514_396,
    28_561_223,
    16_498_228,
    17_313_057
], dtype=float)
fcf_proj_m = fcf_proj / 1e6

# ==============================
# FUNCIONES AUXILIARES
# ==============================

def line_chart(x, ys, labels, title, ylabel, figsize=(7,4)):
    fig, ax = plt.subplots(figsize=figsize)
    for y, lab in zip(ys, labels):
        ax.plot(x, y, marker="o", linewidth=2, label=lab)
    ax.set_title(title)
    ax.set_xlabel("Año")
    ax.set_ylabel(ylabel)
    ax.grid(alpha=0.3)
    ax.legend()
    st.pyplot(fig)

def calc_ev_from_scenario(fcf, wacc, g):
    """
    Recalcula EV con WACC y g elegidos por el usuario
    usando un DCF clásico: sum FCF/(1+WACC)^t + TV/(1+WACC)^n.
    """
    t = np.arange(1, len(fcf)+1)
    pv_fcf = fcf / (1 + wacc)**t
    fcf_last = fcf[-1]
    tv = fcf_last * (1 + g) / (wacc - g)
    pv_tv = tv / (1 + wacc)**len(fcf)
    return pv_fcf.sum(), pv_tv, pv_fcf.sum() + pv_tv

# ==============================
# SIDEBAR
# ==============================
st.sidebar.header("📌 Navegación")
section = st.sidebar.radio(
    "Ir a:",
    [
        "Resumen ejecutivo",
        "Explorador de ratios",
        "Análisis horizontal / vertical",
        "WACC y estructura de capital",
        "Simulador de valoración (EV)",
        "FCF y visualizaciones avanzadas",
        "Conclusiones"
    ]
)

# ==============================
# 1) RESUMEN EJECUTIVO
# ==============================
if section == "Resumen ejecutivo":
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("EV (Bs)", f"{ev_bs_base:,.0f}")
        st.metric("EV en USD (6.86)", f"{ev_usd_686_base:,.0f}")

    with col2:
        st.metric("WACC base", f"{wacc_base*100:.2f} %")
        st.metric("g a largo plazo", f"{g_base*100:.2f} %")

    with col3:
        margen_eb_24 = ebitda_hist[-1] / ventas_hist[-1]
        margen_net_24 = unet_hist[-1] / ventas_hist[-1]
        st.metric("Margen EBITDA 2024", f"{margen_eb_24*100:.1f} %")
        st.metric("Margen neto 2024", f"{margen_net_24*100:.1f} %")

    st.markdown("---")
    st.subheader("Historia y proyección de resultados")

    line_chart(
        years_all,
        [ventas_all / 1e6, ebitda_all / 1e6, unet_all / 1e6],
        ["Ventas (MM Bs)", "EBITDA (MM Bs)", "Utilidad neta (MM Bs)"],
        "Ventas y resultados (histórico + proyección)",
        "MM Bs"
    )

    st.info(
        "La empresa mantiene ventas crecientes, con márgenes positivos y flujos de caja "
        "libres suficientes para justificar un valor económico relevante."
    )

# ==============================
# 2) EXPLORADOR DE RATIOS (interactivo)
# ==============================
elif section == "Explorador de ratios":
    st.subheader("Explorador interactivo de ratios")

    # Ratios básicos sobre histórico
    margen_ebitda = ebitda_hist / ventas_hist
    margen_neto = unet_hist / ventas_hist
    roe = unet_hist / equity_hist
    roa = unet_hist / assets_hist
    leverage = 1 - equity_hist / assets_hist

    df_ratios = pd.DataFrame({
        "Año": years_hist,
        "Margen EBITDA": margen_ebitda,
        "Margen neto": margen_neto,
        "ROE": roe,
        "ROA": roa,
        "Deuda/Activo": leverage
    })

    st.dataframe(
        df_ratios.style.format({
            "Margen EBITDA": "{:.2%}",
            "Margen neto": "{:.2%}",
            "ROE": "{:.2%}",
            "ROA": "{:.2%}",
            "Deuda/Activo": "{:.2%}",
        }),
        use_container_width=True
    )

    st.markdown("### Selecciona qué ratios quieres graficar")

    opciones = {
        "Margen EBITDA": margen_ebitda * 100,
        "Margen neto": margen_neto * 100,
        "ROE": roe * 100,
        "ROA": roa * 100,
        "Deuda/Activo": leverage * 100
    }

    seleccion = st.multiselect(
        "Ratios a mostrar (%)",
        list(opciones.keys()),
        default=["Margen EBITDA", "Margen neto"]
    )

    if seleccion:
        ys = [opciones[k] for k in seleccion]
        line_chart(
            years_hist,
            ys,
            seleccion,
            "Ratios seleccionados",
            "%"
        )
    else:
        st.warning("Selecciona al menos un ratio para visualizarlo.")

# ==============================
# 3) ANÁLISIS H / V
# ==============================
elif section == "Análisis horizontal / vertical":
    st.subheader("Análisis horizontal – crecimiento relativo")

    growth_assets = assets_hist / assets_hist[0] - 1
    growth_equity = equity_hist / equity_hist[0] - 1

    df_ah = pd.DataFrame({
        "Año": years_hist,
        "Activo total": assets_hist,
        "Patrimonio": equity_hist,
        "Crec. activo vs 2019": growth_assets,
        "Crec. patrimonio vs 2019": growth_equity
    })

    st.dataframe(
        df_ah.style.format({
            "Activo total": "{:,.0f}",
            "Patrimonio": "{:,.0f}",
            "Crec. activo vs 2019": "{:.1%}",
            "Crec. patrimonio vs 2019": "{:.1%}",
        }),
        use_container_width=True
    )

    line_chart(
        years_hist,
        [growth_assets * 100, growth_equity * 100],
        ["Activo total", "Patrimonio"],
        "Crecimiento vs 2019 (%)",
        "%"
    )

    st.markdown("---")
    st.subheader("Análisis vertical – estructura de financiamiento")

    equity_ratio = equity_hist / assets_hist
    debt_ratio = 1 - equity_ratio

    df_av = pd.DataFrame({
        "Año": years_hist,
        "Equity/Activo": equity_ratio,
        "Deuda/Activo": debt_ratio
    })

    st.dataframe(
        df_av.style.format({
            "Equity/Activo": "{:.1%}",
            "Deuda/Activo": "{:.1%}",
        }),
        use_container_width=True
    )

    fig, ax = plt.subplots(figsize=(6,4))
    ax.stackplot(
        years_hist,
        equity_ratio * 100,
        debt_ratio * 100,
        labels=["Equity (%)", "Deuda (%)"],
        colors=["#7a0a2a", "#c9a1b5"],
        alpha=0.8
    )
    ax.set_title("Estructura de financiamiento (%)")
    ax.set_xlabel("Año")
    ax.set_ylabel("% sobre activo total")
    ax.legend(loc="upper right")
    ax.grid(alpha=0.2)
    st.pyplot(fig)

# ==============================
# 4) WACC y estructura de capital
# ==============================
elif section == "WACC y estructura de capital":
    st.subheader("WACC y estructura de capital")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**Parámetros clave (base case)**")
        df_wacc = pd.DataFrame({
            "Concepto": [
                "WACC base",
                "g largo plazo",
            ],
            "Valor": [
                f"{wacc_base*100:.2f} %",
                f"{g_base*100:.2f} %",
            ]
        })
        st.table(df_wacc)

        st.info(
            "El WACC incorpora costo de equity vía CAPM (con riesgo país) y "
            "costo de deuda basado en bonos soberanos. "
            "La g a largo plazo refleja un crecimiento moderado del FCF."
        )

    with col2:
        st.write("**Sensibilidad rápida de WACC y g**")
        wacc_user = st.slider(
            "WACC (%)", min_value=10.0, max_value=25.0,
            value=float(wacc_base*100), step=0.25
        ) / 100
        g_user = st.slider(
            "g largo plazo (%)", min_value=0.0, max_value=8.0,
            value=float(g_base*100), step=0.25
        ) / 100

        pv_fcf_s, pv_tv_s, ev_s = calc_ev_from_scenario(fcf_proj, wacc_user, g_user)

        st.metric("EV escenario (Bs)", f"{ev_s:,.0f}")
        st.caption(
            f"PV FCF = {pv_fcf_s/1e6:,.1f} MM Bs | "
            f"PV TV = {pv_tv_s/1e6:,.1f} MM Bs"
        )

        delta = ev_s - ev_bs_base
        signo = "mayor" if delta > 0 else "menor"
        st.write(
            f"Comparado con el caso base, este escenario da un valor "
            f"{signo} en aproximadamente **{abs(delta)/1e6:,.1f} MM Bs**."
        )

# ==============================
# 5) SIMULADOR DE VALORACIÓN (EV)
# ==============================
elif section == "Simulador de valoración (EV)":
    st.subheader("Simulador interactivo de valoración (EV)")

    st.write(
        "Aquí puedes jugar con el WACC y la tasa de crecimiento a largo plazo (g) "
        "para ver cómo cambia el Enterprise Value de INTI."
    )

    col_top = st.columns(3)
    col_wacc, col_g, col_dummy = col_top

    with col_wacc:
        wacc_s = st.slider(
            "WACC (%)",
            min_value=12.0, max_value=25.0,
            value=float(wacc_base*100),
            step=0.25
        ) / 100

    with col_g:
        g_s = st.slider(
            "g a largo plazo (%)",
            min_value=0.0, max_value=8.0,
            value=float(g_base*100),
            step=0.25
        ) / 100

    pv_fcf_s, pv_tv_s, ev_s = calc_ev_from_scenario(fcf_proj, wacc_s, g_s)

    col_ev1, col_ev2, col_ev3 = st.columns(3)
    with col_ev1:
        st.metric("EV escenario (Bs)", f"{ev_s:,.0f}")
    with col_ev2:
        st.metric("EV base (Bs)", f"{ev_bs_base:,.0f}")
    with col_ev3:
        delta = ev_s - ev_bs_base
        st.metric("Diferencia vs base (Bs)", f"{delta:,.0f}")

    st.markdown("---")

    fig, ax = plt.subplots(figsize=(7,4))
    ax.bar(
        ["PV FCF", "PV Valor terminal"],
        [pv_fcf_s/1e6, pv_tv_s/1e6],
        color=["#7a0a2a", "#c9a1b5"]
    )
    ax.set_ylabel("MM Bs")
    ax.set_title("Descomposición del EV (escenario elegido)")
    ax.grid(axis="y", alpha=0.3)
    for x, y in zip(["PV FCF", "PV Valor terminal"], [pv_fcf_s/1e6, pv_tv_s/1e6]):
        ax.text(x, y*1.02, f"{y:,.1f}", ha="center")
    st.pyplot(fig)

    st.info(
        "Este simulador muestra cuán sensible es el valor de INTI a cambios en la tasa de "
        "descuento (WACC) y en el crecimiento de largo plazo (g). Es ideal para discutir "
        "escenarios conservadores vs. optimistas en clase."
    )

# ==============================
# 6) FCF y VISUALIZACIONES AVANZADAS
# ==============================
elif section == "FCF y visualizaciones avanzadas":
    st.subheader("Flujo de caja libre (FCF) proyectado")

    df_fcf = pd.DataFrame({
        "Año": years_proj,
        "FCF (MM Bs)": fcf_proj_m
    })
    st.dataframe(
        df_fcf.style.format({"FCF (MM Bs)": "{:.1f}"}),
        use_container_width=True
    )

    fig, ax = plt.subplots(figsize=(7,4))
    ax.plot(years_proj, fcf_proj_m, marker="o", linewidth=2, color="#7a0a2a")
    ax.fill_between(years_proj, fcf_proj_m, 0, alpha=0.25, color="#7a0a2a")
    ax.set_title("FCF proyectado (MM Bs)")
    ax.set_xlabel("Año")
    ax.set_ylabel("FCF (MM Bs)")
    ax.grid(alpha=0.3)
    st.pyplot(fig)

    st.markdown("---")
    st.subheader("GIFs de la valoración (para la presentación)")

    col_g1, col_g2 = st.columns(2)

    with col_g1:
        st.markdown("**GIF – FCF proyectado (línea guindo + área)**")
        try:
            st.image("FCF_Proyectado_Guindo.gif", use_column_width=True)
        except Exception:
            st.warning("No encontré `FCF_Proyectado_Guindo.gif` en la carpeta. "
                       "Guárdalo al lado de `app.py` para mostrarlo aquí.")

    with col_g2:
        st.markdown("**GIF – Construcción del valor presente acumulado (EV)**")
        try:
            st.image("Valor_Presente_Acumulado_EV_real.gif", use_column_width=True)
        except Exception:
            st.warning("No encontré `Valor_Presente_Acumulado_EV_real.gif`. "
                       "Guárdalo en la misma carpeta que `app.py`.")

# ==============================
# 7) CONCLUSIONES
# ==============================
elif section == "Conclusiones":
    st.subheader("Conclusiones integrales de la valoración")

    st.markdown("""
- **Márgenes operativos fortalecidos y en estabilización**, reflejando una operación eficiente.
- **Gestión más eficiente del capital de trabajo**, especialmente en cobranzas e inventarios.
- **CAPEX de reposición con expansión moderada**, lo que evita presionar el flujo de caja.
- **Flujo de caja libre siempre positivo y relativamente creciente** en el horizonte proyectado.
- **Estructura de capital sana**, con predominio de patrimonio y un nivel de apalancamiento manejable.
- Bajo los supuestos del modelo, el **Enterprise Value (EV)** estimado es de aproximadamente  
  **Bs {:,.0f}**, equivalente a **USD {:,.0f} (TC 6.86)** y **USD {:,.0f} (TC 10.56)**.
    """.format(ev_bs_base, ev_usd_686_base, ev_usd_1056_base))

    st.success(
        "El ejercicio de valoración muestra que INTI es una empresa sólida, con capacidad "
        "de seguir generando valor económico en un contexto de crecimiento moderado y "
        "riesgo país relevante."
    )
