from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health_check():
    response= client.get("/")
    assert response.status_code==200
    assert response.json() == {"estado":"online"}

def test_crear_y_listar_tarjeta():
    nueva = {
        "titulo":"Subir imagen docker",
        "contenido":"Contenizar imagen con Postgress",
        "prioridad":"alta",
        "tags":"docker,postgress"
    }
    res_post= client.post("/cards/",json=nueva)
    assert res_post.status_code==201
    datos = res_post.json()
    assert datos["titulo"] == "Subir imagen docker"
    assert datos["estado"] == "inbox"

    res_get = client.get("/cards/")
    assert res_get.status_code==200
    assert len(res_get.json()) >=1
def test_actualizar_y_mostrar():
    nueva = {
        "titulo": "Integrar LangGraph",
        "contenido": "Configurar grafos",
        "prioridad": "alta",
        "tags": "langgraph"
    }
    res_post=client.post("/cards/",json=nueva)
    card_id=res_post.json()["id"]

    actualizacion = {
    "titulo": "Integrar LangGraph v2",
    "estado": "doing",
    "prioridad": "media"
}
    res_path=client.patch(f"/cards/{card_id}",json=actualizacion)
    datos= res_path.json()
    assert datos["estado"]=="doing"
    assert datos["prioridad"]=="media"

def test_eliminar_y_buscar_despues():
    nueva = {
        "titulo": "Integrar obsidian",
        "contenido": "Crear segundo cerebro",
        "prioridad": "baja",
        "tags": "obsidian"
    }
    res_post = client.post("/cards/", json=nueva)
    assert res_post.status_code == 201
    card_id = res_post.json()["id"]

    res_delete = client.delete(f"/cards/{card_id}")
    assert res_delete.status_code == 204

    res_get = client.get(f"/cards/{card_id}")
    assert res_get.status_code == 404
    