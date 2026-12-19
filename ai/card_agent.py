from typing import Literal, TypedDict
from langgraph.graph import StateGraph, START, END
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field
from ai.rag_obsidian import buscar_notas_relacionadas


class ClasificacionLLM(BaseModel):
    prioridad: Literal["baja", "media", "alta"] = Field(
        description="Prioridad sugerida segun el impacto tecnico o urgencia"
    )
    tags: list[str] = Field(
        description="De 1 a 4 etiquetas cortas en minuscula y sin espacios, (ej: redis,cache,sql)"
    )
    resumen: str = Field(
        description="Resumen claro en una sola frase corta de la idea"
    )


class CardAgentState(TypedDict):
    titulo: str
    contenido: str
    prioridad: str
    tags: str
    resumen: str
    obsidian_md: str
    notas_relacionadas: list[dict]


_llm_estructurado = None


def get_llm_estructurado():
    global _llm_estructurado
    if _llm_estructurado is None:
        llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
        _llm_estructurado = llm.with_structured_output(ClasificacionLLM)
    return _llm_estructurado


def buscar_contexto_obsidian(state: CardAgentState) -> dict:
    consulta = f"{state['titulo']} {state['contenido']}"
    notas = buscar_notas_relacionadas(consulta, k=2)
    return {"notas_relacionadas": notas}


def clasificar_rapido(state: CardAgentState) -> dict:
    texto = f"{state['titulo']} {state['contenido']}".lower()

    keywords = ["aws", "docker", "terraform", "python", "fastapi", "langgraph", "rag", "obsidian"]
    tags = [kw for kw in keywords if kw in texto]
    prioridad = (
        "alta"
        if any(w in texto for w in ["urgente", "produccion", "deploy", "aws", "terraform"])
        else "media"
    )
    resumen = state["contenido"][:120].strip()
    return {
        "prioridad": prioridad,
        "tags": ",".join(tags),
        "resumen": resumen,
    }


def clasificar_con_llm(state: CardAgentState) -> dict:
    contexto = "\n".join(
        f"- [[{n['archivo']}]]: {n['contenido'][:250]}"
        for n in state["notas_relacionadas"]
    ) or "Sin notas relacionadas."
    prompt = (
        f"Clasifica esta nota tecnica de un ingeniero de Cloud/IA.\n"
        f"Titulo: {state['titulo']}\n"
        f"Contenido: {state['contenido']}\n"
        f"Contexto de mis apuntes previos en obsidian:\n{contexto}"
    )
    try:
        resultado: ClasificacionLLM = get_llm_estructurado().invoke(prompt)
        return {
            "prioridad": resultado.prioridad,
            "tags": ",".join(t.lower().strip() for t in resultado.tags),
            "resumen": resultado.resumen,
        }
    except Exception:
        return {
            "prioridad": state["prioridad"],
            "tags": "general",
            "resumen": state["resumen"],
        }


def decidir_siguiente_paso(state: CardAgentState) -> Literal["obsidian", "clasificar_con_llm"]:
    if state["tags"]:
        return "obsidian"
    return "clasificar_con_llm"


def generar_markdown_obsidian(state: CardAgentState) -> dict:
    tags_lista = ["-".join(t.lower().split()) for t in state.get("tags", "").split(",") if t.strip()]
    tags_yaml = "\n".join(f"  - {t}" for t in tags_lista) if tags_lista else "  []"
    archivos_unicos = list(dict.fromkeys(n["archivo"] for n in state["notas_relacionadas"]))
    seccion_links = (
        "\n## Notas relacionadas\n" + "\n".join(f"- [[{a}]]" for a in archivos_unicos) + "\n"
        if archivos_unicos
        else ""
    )
    md = (
        f"---\n"
        f"titulo: \"{state['titulo']}\"\n"
        f"prioridad: {state['prioridad']}\n"
        f"estado: inbox\n"
        f"tags:\n{tags_yaml}\n"
        f"---\n\n"
        f"# {state['titulo']}\n\n"
        f"> **Resumen:** {state['resumen']}\n\n"
        f"## Contenido original\n{state['contenido']}\n"
        f"{seccion_links}"
    )
    return {"obsidian_md": md}


builder = StateGraph(CardAgentState)

builder.add_node("buscar_rag", buscar_contexto_obsidian)
builder.add_node("clasificar_rapido", clasificar_rapido)
builder.add_node("clasificar_con_llm", clasificar_con_llm)
builder.add_node("obsidian", generar_markdown_obsidian)

builder.add_edge(START, "buscar_rag")
builder.add_edge("buscar_rag", "clasificar_rapido")

builder.add_conditional_edges("clasificar_rapido", decidir_siguiente_paso)
builder.add_edge("clasificar_con_llm", "obsidian")
builder.add_edge("obsidian", END)

card_agent = builder.compile()