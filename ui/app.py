import os
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="OpsPilot AI — Kanban", page_icon="🧠", layout="wide")
st.title("🧠 OpsPilot AI — Basado en Kanban")

ESTADOS = [
    ("inbox", "📥 Inbox"),
    ("todo", "📝 Todo"),
    ("doing", "⚡ Doing"),
    ("done", "✅ Done"),
]

COLOR_PRIORIDAD = {
    "alta": "🔴",
    "media": "🟡",
    "baja": "🟢",
}


def cargar_tarjetas():
    resp = requests.get(f"{API_URL}/cards/", timeout=10)
    resp.raise_for_status()
    return resp.json()

with st.sidebar:
    st.header("➕ Nueva tarjeta")
    with st.form("form_nueva_tarjeta", clear_on_submit=True):
        titulo = st.text_input("Título")
        contenido = st.text_area("Contenido / Idea en bruto")
        prioridad = st.selectbox("Prioridad inicial", ["baja", "media", "alta"], index=1)
        enviar = st.form_submit_button("Crear en Inbox", use_container_width=True)

        if enviar and titulo.strip():
            payload = {
                "titulo": titulo.strip(),
                "contenido": contenido.strip(),
                "prioridad": prioridad,
                "tags": "",
            }
            r = requests.post(f"{API_URL}/cards/", json=payload, timeout=10)
            if r.status_code == 201:
                st.success("Tarjeta creada ✅")
                st.rerun()
            else:
                st.error(f"Error al crear: {r.status_code} - {r.text}")

    st.divider()
    st.header("📚 Memoria RAG")
    if st.button("🔄 Reindexar vault (.md)", use_container_width=True):
        with st.spinner("Indexando apuntes en ChromaDB..."):
            r = requests.post(f"{API_URL}/cards/rag/index", timeout=60)
            if r.status_code == 200:
                chunks = r.json().get("chunks_indexados", 0)
                st.success(f"Indexados {chunks} chunks ✅")
            else:
                st.error(f"Error RAG: {r.text}")

try:
    tarjetas = cargar_tarjetas()
except Exception as e:
    st.error(f"No puedo conectar con la API en {API_URL}. ¿Está Docker levantado?\n\n{e}")
    st.stop()

columnas = st.columns(len(ESTADOS))

for col, (estado_key, estado_label) in zip(columnas, ESTADOS):
    with col:
        cards_col = [c for c in tarjetas if c.get("estado") == estado_key]
        st.subheader(f"{estado_label} ({len(cards_col)})")

        for card in cards_col:
            icono = COLOR_PRIORIDAD.get(card.get("prioridad", "media"), "⚪")
            with st.container(border=True):
                st.markdown(f"**{icono} {card['titulo']}**")
                st.caption(card.get("contenido", ""))

                tags_raw = card.get("tags") or ""
                if tags_raw.strip():
                    tags_fmt = " ".join(f"`#{t.strip()}`" for t in tags_raw.split(",") if t.strip())
                    st.markdown(tags_fmt)

                if card.get("resumen_ia"):
                    st.info(f"IA:")

                if card.get("obsidian_md"):
                    with st.expander("📄 Ver nota Markdown (RAG)"):
                        st.markdown(card["obsidian_md"])

                b1, b2 = st.columns(2)
                with b1:
                    if st.button("🤖 Analizar", key=f"ai_{card['id']}", use_container_width=True):
                        with st.spinner("Ejecutando LangGraph + RAG..."):
                            r = requests.post(f"{API_URL}/cards/{card['id']}/analyze", timeout=60)
                            if r.status_code == 200:
                                st.rerun()
                            else:
                                st.error(r.text)
                with b2:
                    if st.button("🗑️ Borrar", key=f"del_{card['id']}", use_container_width=True):
                        r = requests.delete(f"{API_URL}/cards/{card['id']}", timeout=10)
                        if r.status_code in (200, 204):
                            st.rerun()

                opciones_mover = [k for k, _ in ESTADOS]
                idx_actual = opciones_mover.index(estado_key)
                nuevo_estado = st.selectbox(
                    "Mover a:",
                    opciones_mover,
                    index=idx_actual,
                    key=f"move_{card['id']}",
                    label_visibility="collapsed",
                )
                if nuevo_estado != estado_key:
                    requests.patch(
                        f"{API_URL}/cards/{card['id']}",
                        json={"estado": nuevo_estado},
                        timeout=10,
                    )
                    st.rerun()