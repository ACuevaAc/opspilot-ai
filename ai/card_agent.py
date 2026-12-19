from typing import Literal, TypedDict
from langgraph.graph import StateGraph, START, END

class CardAgentState(TypedDict):
    titulo: str
    contenido: str
    prioridad: str
    tags: str
    resumen: str
    obsidian_md: str
def clasificar_rapido(state: CardAgentState) -> dict: 
    texto= f"{state['titulo']} {state['contenido']}".lower()
    
    keywords = ["aws","docker","terraform","python","fastapi","langgraph","rag","obsidian"]
    tags = [kw for kw in keywords if kw in texto]
    prioridad = (
        "alta"
        if any(w in texto for w in["urgente","produccion","deploy","aws","terraform"])
        else "media"
    )
    resumen= state["contenido"][:120].strip()
    return {
        "prioridad": prioridad,
        "tags":",".join(tags),
        "resumen": resumen, 
    }
def clasificar_con_llm(state: CardAgentState) -> dict:
    return {
        "tags":"por-revisar",
        "prioridad": state["prioridad"],
        "resumen": state["resumen"],
    }
def decidir_siguiente_paso(state: CardAgentState) -> Literal["obsidian","clasificar_con_llm"]:
    if state["tags"]:
        return "obsidian"
    return "clasificar_con_llm"

def generar_markdown_obsidian(state: CardAgentState) -> dict:
    tags_lista= [t.strip() for t in state["tags"].split(",") if t.strip()]
    tags_yaml = "\n".join(f" - {t}" for t in tags_lista)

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
    )
    return {"obsidian_md":md}

builder = StateGraph(CardAgentState)
builder.add_node("clasificar_rapido",clasificar_rapido)
builder.add_node("clasificar_con_llm",clasificar_con_llm)
builder.add_node("obsidian",generar_markdown_obsidian)

builder.add_edge(START, "clasificar_rapido")
builder.add_conditional_edges("clasificar_rapido",decidir_siguiente_paso)
builder.add_edge("clasificar_con_llm","obsidian")
builder.add_edge("obsidian",END)

card_agent= builder.compile()
