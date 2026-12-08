import random
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

# -------------------------
# Configuración
# -------------------------
st.set_page_config(page_title="Apuntes de Obstetricia", page_icon="📘", layout="centered")

# Escribe aquí su nombre para mostrar una dedicatoria (déjalo vacío para ocultarla)
PARA = ""

COLUMNS = ["Fecha", "Tipo", "Tema", "Subtema", "Contenido", "Respuesta", "Importante"]
CSV_PATH = Path(__file__).parent / "apuntes.csv"

TEMAS = [
    "Atención prenatal",
    "Síndromes hipertensivos",
    "Preeclampsia",
    "Diabetes gestacional",
    "Hemorragia de la primera mitad",
    "Hemorragia de la segunda mitad",
    "Parto prematuro",
    "Rotura prematura de membranas",
    "Corioamnionitis",
    "Trabajo de parto",
    "Cesárea",
    "Puerperio",
    "Embarazo adolescente",
]

SUBTEMAS = {
    "Atención prenatal": ["Controles", "Exámenes", "Suplementación", "Signos de alarma"],
    "Síndromes hipertensivos": ["Hipertensión gestacional", "Hipertensión crónica",
                                "Preeclampsia sobreagregada"],
    "Preeclampsia": ["Sin criterios de severidad", "Con criterios de severidad",
                     "Eclampsia", "Síndrome HELLP", "Manejo"],
    "Diabetes gestacional": ["Diagnóstico", "Control", "Riesgos"],
    "Hemorragia de la primera mitad": ["Aborto", "Embarazo ectópico", "Enfermedad trofoblástica"],
    "Hemorragia de la segunda mitad": ["Placenta previa", "Desprendimiento de placenta",
                                       "Rotura uterina"],
    "Parto prematuro": ["Causas", "Tratamiento", "Prevención"],
    "Rotura prematura de membranas": ["Diagnóstico", "Manejo", "Complicaciones"],
    "Corioamnionitis": ["Diagnóstico", "Tratamiento", "Complicaciones"],
    "Trabajo de parto": ["Periodos", "Partograma", "Mecanismo del parto"],
    "Cesárea": ["Indicaciones", "Postoperatorio", "Complicaciones"],
    "Puerperio": ["Fisiológico", "Complicaciones", "Cuidados", "Lactancia"],
    "Embarazo adolescente": ["Riesgos", "Atención", "Aspectos psicosociales"],
}

GLOSARIO = {
    "Aborto": "Interrupción del embarazo antes de las 22 semanas o con un feto de menos de 500 g.",
    "Cesárea": "Nacimiento del feto mediante una incisión en la pared abdominal y en el útero.",
    "Corioamnionitis": "Infección intraamniótica: inflamación o infección del líquido amniótico, "
                       "las membranas, la placenta o la decidua.",
    "Desprendimiento de placenta": "Separación de una placenta normalmente insertada antes del "
                                   "nacimiento del feto.",
    "Diabetes gestacional": "Diabetes diagnosticada por primera vez en el 2.º o 3.º trimestre, "
                            "que no era claramente preexistente.",
    "Eclampsia": "Convulsiones tónico-clónicas en una gestante con preeclampsia, sin otra causa "
                 "que las explique.",
    "Embarazo ectópico": "Implantación del embrión fuera de la cavidad uterina, sobre todo en la "
                         "trompa.",
    "Parto prematuro": "Nacimiento antes de las 37 semanas completas de gestación.",
    "Placenta previa": "Placenta implantada sobre el orificio cervical interno o muy cerca de él.",
    "Preeclampsia": "Hipertensión (≥ 140/90 mmHg) que aparece después de las 20 semanas, con "
                    "proteinuria o, aun sin ella, con signos de daño en órganos (plaquetas bajas, "
                    "alteración hepática o renal, cefalea, alteraciones visuales, edema pulmonar).",
    "Puerperio": "Periodo desde la salida de la placenta hasta unas 6 semanas (42 días) después "
                 "del parto.",
    "Rotura prematura de membranas": "Rotura de las membranas ovulares antes del inicio del "
                                     "trabajo de parto.",
    "Síndrome HELLP": "Hemólisis, enzimas hepáticas elevadas y plaquetas bajas; forma grave de "
                      "preeclampsia.",
}


# -------------------------
# Datos
# -------------------------
def a_bool(valor) -> bool:
    return str(valor).strip().lower() in {"sí", "si", "true", "1", "yes"}


def tabla_vacia() -> pd.DataFrame:
    df = pd.DataFrame({col: pd.Series(dtype=str) for col in COLUMNS})
    df["Importante"] = df["Importante"].astype(bool)
    return df


def load_data() -> pd.DataFrame:
    if not CSV_PATH.exists():
        return tabla_vacia()
    try:
        df = pd.read_csv(CSV_PATH, dtype=str, keep_default_na=False)
    except Exception as error:
        # Nunca seguimos con una tabla vacía: al guardar se borrarían todos los apuntes.
        st.error(f"No se pudo leer {CSV_PATH.name}: {error}")
        st.stop()
    for col in COLUMNS:
        if col not in df.columns:
            df[col] = ""
    df = df[COLUMNS].copy()
    df["Importante"] = df["Importante"].map(a_bool)
    return df.reset_index(drop=True)


def save_data(df: pd.DataFrame) -> None:
    df = df.copy()
    for col in COLUMNS:
        if col not in df.columns:
            df[col] = ""
    df["Importante"] = df["Importante"].map(lambda v: "Sí" if a_bool(v) else "No")
    df[COLUMNS].fillna("").to_csv(CSV_PATH, index=False)


def append_record(tipo, tema, subtema, contenido, importante) -> None:
    df = load_data()
    nuevo = pd.DataFrame([{
        "Fecha": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "Tipo": tipo,
        "Tema": tema,
        "Subtema": subtema or "General",
        "Contenido": contenido,
        "Respuesta": "",
        "Importante": importante,
    }])
    save_data(pd.concat([df, nuevo], ignore_index=True))


def opciones_subtema(tema: str) -> list:
    return ["General"] + SUBTEMAS.get(tema, [])


# -------------------------
# Acciones (callbacks)
# -------------------------
def guardar_nuevo() -> None:
    ss = st.session_state
    if ss.nuevo_modo == "Elegir de la lista":
        tema = ss.get("nuevo_tema_sel", "")
    else:
        tema = ss.get("nuevo_tema_txt", "")
    tema = (tema or "").strip()
    contenido = (ss.get("nuevo_contenido") or "").strip()
    tipo = ss.nuevo_tipo

    if not tema or not contenido:
        ss.mensaje = ("warning", "⚠ Falta el tema o el texto.")
        return

    append_record(tipo, tema, ss.get("nuevo_subtema", "General"), contenido,
                  ss.get("nuevo_importante", False))
    ss.nuevo_contenido = ""
    ss.nuevo_importante = False
    ss.mensaje = ("success", f"✅ {tipo} guardado.")


def siguiente_tarjeta(total: int) -> None:
    ss = st.session_state
    if total > 1:
        opciones = [i for i in range(total) if i != ss.tarjeta]
        ss.tarjeta = random.choice(opciones)
    ss.mostrar_reverso = False


# -------------------------
# Interfaz
# -------------------------
datos = load_data()
apuntes = datos[datos["Tipo"] == "Apunte"]
preguntas = datos[datos["Tipo"] == "Pregunta"]
pendientes = preguntas[preguntas["Respuesta"].str.strip() == ""]

st.markdown("## 📘 Apuntes de Obstetricia")
if PARA:
    st.caption(f"Hecho con cariño para {PARA} 💗")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Apuntes", len(apuntes))
c2.metric("Preguntas", len(preguntas))
c3.metric("Por responder", len(pendientes))
c4.metric("Importantes", int(datos["Importante"].sum()))

with st.sidebar:
    st.header("📖 Glosario clínico")
    termino = st.selectbox("Término", sorted(GLOSARIO.keys()))
    st.info(GLOSARIO[termino])
    st.caption("Definiciones de repaso. Compáralas siempre con la guía o protocolo de tu curso.")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📝 Nuevo", "📚 Mis apuntes", "🔎 Buscar", "🧪 Estudiar", "❓ Preguntas",
])

# -------------------------
# Tab 1: Nuevo apunte o pregunta
# -------------------------
with tab1:
    st.radio("¿Qué quieres guardar?", ["Apunte", "Pregunta"], key="nuevo_tipo", horizontal=True)
    st.radio("Tema", ["Elegir de la lista", "Escribir otro"], key="nuevo_modo", horizontal=True)
    if st.session_state.nuevo_modo == "Elegir de la lista":
        tema_actual = st.selectbox("Tema", TEMAS, key="nuevo_tema_sel",
                                   label_visibility="collapsed")
    else:
        tema_actual = st.text_input("Tema", key="nuevo_tema_txt",
                                    placeholder="Ej.: Anemia en el embarazo",
                                    label_visibility="collapsed")

    st.selectbox("Subtema", opciones_subtema(tema_actual), key="nuevo_subtema")
    etiqueta = ("Escribe tu apunte" if st.session_state.nuevo_tipo == "Apunte"
                else "Escribe tu pregunta (luego podrás responderla en ❓ Preguntas)")
    st.text_area(etiqueta, height=160, key="nuevo_contenido")
    st.checkbox("📌 Marcar como importante", key="nuevo_importante")
    st.button("Guardar", type="primary", on_click=guardar_nuevo)

    if "mensaje" in st.session_state:
        tipo_msg, texto = st.session_state.pop("mensaje")
        getattr(st, tipo_msg)(texto)

# -------------------------
# Tab 2: Ver, editar y borrar
# -------------------------
with tab2:
    if datos.empty:
        st.info("Aún no hay apuntes guardados.")
    else:
        st.caption("Puedes corregir cualquier celda. Para borrar, selecciona la fila "
                   "(casilla de la izquierda) y pulsa el ícono de papelera. "
                   "Luego pulsa **Guardar cambios**.")
        st.session_state.setdefault("version_editor", 0)
        editado = st.data_editor(
            datos,
            key=f"editor_{st.session_state.version_editor}",
            num_rows="dynamic",
            hide_index=True,
            width="stretch",
            column_config={
                "Fecha": st.column_config.TextColumn(disabled=True),
                "Tipo": st.column_config.SelectboxColumn(options=["Apunte", "Pregunta"],
                                                         required=True),
                "Contenido": st.column_config.TextColumn(width="large"),
                "Respuesta": st.column_config.TextColumn(width="medium"),
                "Importante": st.column_config.CheckboxColumn("📌"),
            },
        )
        if st.button("💾 Guardar cambios", type="primary"):
            editado = editado.copy()
            editado["Fecha"] = editado["Fecha"].replace("", None).fillna(
                datetime.now().strftime("%Y-%m-%d %H:%M"))
            editado["Tipo"] = editado["Tipo"].fillna("Apunte")
            editado["Subtema"] = editado["Subtema"].replace("", None).fillna("General")
            editado["Importante"] = editado["Importante"].fillna(False)
            save_data(editado.fillna(""))
            st.session_state.version_editor += 1
            st.rerun()

        if not apuntes.empty:
            st.subheader("📊 Apuntes por tema")
            st.bar_chart(apuntes["Tema"].value_counts(), horizontal=True)

        st.download_button(
            label="📥 Descargar copia de seguridad (CSV)",
            data=CSV_PATH.read_bytes() if CSV_PATH.exists() else b"",
            file_name=f"apuntes_obstetricia_{datetime.now():%Y-%m-%d}.csv",
            mime="text/csv",
        )

# -------------------------
# Tab 3: Buscar
# -------------------------
with tab3:
    palabra = st.text_input("🔎 Buscar en temas, apuntes, preguntas y respuestas")
    f1, f2 = st.columns(2)
    tipos = f1.multiselect("Tipo", ["Apunte", "Pregunta"], default=["Apunte", "Pregunta"])
    temas_filtro = f2.multiselect("Tema", sorted(datos["Tema"].unique()))
    solo_imp = st.checkbox("Solo importantes", key="buscar_imp")
    por_fecha = st.toggle("Filtrar por fechas")

    resultado = datos[datos["Tipo"].isin(tipos)]
    if palabra:
        texto = (resultado["Tema"] + " " + resultado["Subtema"] + " "
                 + resultado["Contenido"] + " " + resultado["Respuesta"])
        resultado = resultado[texto.str.contains(palabra, case=False, regex=False)]
    if temas_filtro:
        resultado = resultado[resultado["Tema"].isin(temas_filtro)]
    if solo_imp:
        resultado = resultado[resultado["Importante"]]
    if por_fecha:
        rango = st.date_input("Desde – hasta", value=(datetime.now().date(),) * 2)
        if isinstance(rango, (list, tuple)) and len(rango) == 2:
            fechas = pd.to_datetime(resultado["Fecha"], errors="coerce").dt.date
            resultado = resultado[(fechas >= rango[0]) & (fechas <= rango[1])]

    st.caption(f"{len(resultado)} resultado(s)")
    st.dataframe(resultado, hide_index=True, width="stretch",
                 column_config={"Importante": st.column_config.CheckboxColumn("📌")})

# -------------------------
# Tab 4: Modo estudio (tarjetas)
# -------------------------
with tab4:
    e1, e2 = st.columns([3, 1])
    temas_estudio = e1.multiselect("Estudiar solo estos temas (vacío = todos)",
                                   sorted(datos["Tema"].unique()), key="estudio_temas")
    solo_imp_est = e2.checkbox("Solo 📌", key="estudio_imp")

    base = datos.copy()
    if temas_estudio:
        base = base[base["Tema"].isin(temas_estudio)]
    if solo_imp_est:
        base = base[base["Importante"]]

    tarjetas = []
    for _, fila in base.iterrows():
        if fila["Tipo"] == "Apunte":
            tarjetas.append((f"¿Qué recuerdas de **{fila['Tema']}** — {fila['Subtema']}?",
                             fila["Contenido"], fila["Tema"]))
        elif fila["Respuesta"].strip():
            tarjetas.append((fila["Contenido"], fila["Respuesta"], fila["Tema"]))

    if not tarjetas:
        st.info("No hay tarjetas todavía. Guarda apuntes o responde tus preguntas para crearlas.")
    else:
        ss = st.session_state
        ss.setdefault("tarjeta", 0)
        ss.setdefault("mostrar_reverso", False)
        ss.tarjeta %= len(tarjetas)
        frente, reverso, tema_t = tarjetas[ss.tarjeta]

        st.caption(f"Tarjeta {ss.tarjeta + 1} de {len(tarjetas)} · {tema_t}")
        with st.container(border=True):
            st.markdown(f"### {frente}")
            if ss.mostrar_reverso:
                st.divider()
                st.write(reverso)

        b1, b2 = st.columns(2)
        if b1.button("👀 Mostrar respuesta", width="stretch",
                     disabled=ss.mostrar_reverso):
            ss.mostrar_reverso = True
            st.rerun()
        b2.button("🔀 Siguiente tarjeta", width="stretch",
                  on_click=siguiente_tarjeta, args=(len(tarjetas),))

# -------------------------
# Tab 5: Preguntas
# -------------------------
with tab5:
    st.subheader(f"⏳ Por responder ({len(pendientes)})")
    if pendientes.empty:
        st.caption("No tienes preguntas pendientes. 🎉")
    for idx, fila in pendientes.iterrows():
        with st.expander(f"{'📌 ' if fila['Importante'] else ''}{fila['Tema']}: {fila['Contenido'][:70]}"):
            st.write(fila["Contenido"])
            respuesta = st.text_area("Respuesta", key=f"resp_{idx}")
            if st.button("Guardar respuesta", key=f"btn_{idx}"):
                if respuesta.strip():
                    datos.at[idx, "Respuesta"] = respuesta.strip()
                    save_data(datos)
                    st.rerun()
                else:
                    st.warning("Escribe la respuesta primero.")

    respondidas = preguntas[preguntas["Respuesta"].str.strip() != ""]
    st.subheader(f"✅ Respondidas ({len(respondidas)})")
    for _, fila in respondidas.iterrows():
        with st.expander(f"{fila['Tema']}: {fila['Contenido'][:70]}"):
            st.markdown(f"**Pregunta:** {fila['Contenido']}")
            st.markdown(f"**Respuesta:** {fila['Respuesta']}")

st.markdown("---")
st.caption("App educativa de apuntes de obstetricia. No reemplaza las guías clínicas oficiales.")
