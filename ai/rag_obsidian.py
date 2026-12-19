import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

load_dotenv()

VAULT_DIR = Path(os.getenv("OBSIDIAN_VAULT_PATH", "./vault"))
CHROMA_DIR = os.getenv("CHROMA_DB_PATH", "./chroma_db")

_vectorstore = None


def get_vectorstore() -> Chroma:
    global _vectorstore
    if _vectorstore is None:
        embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
        _vectorstore = Chroma(
            collection_name="obsidian_notes",
            embedding_function=embeddings,
            persist_directory=CHROMA_DIR,
        )
    return _vectorstore


def indexar_boveda() -> int:
    if not VAULT_DIR.exists():
        return 0

    documentos: list[Document] = []
    for ruta_md in VAULT_DIR.rglob("*.md"):
        contenido = ruta_md.read_text(encoding="UTF-8")
        documentos.append(
            Document(
                page_content=contenido,
                metadata={
                    "archivo": ruta_md.stem,
                    "ruta": str(ruta_md),
                },
            )
        )

    if not documentos:
        return 0

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=600,
        chunk_overlap=100,
    )
    chunks = splitter.split_documents(documentos)
    get_vectorstore().add_documents(chunks)
    return len(chunks)


def buscar_notas_relacionadas(consulta: str, k: int = 2) -> list[dict]:
    resultados = get_vectorstore().similarity_search(consulta, k)
    return [
        {
            "archivo": doc.metadata.get("archivo", "nota"),
            "contenido": doc.page_content,
        }
        for doc in resultados
    ]