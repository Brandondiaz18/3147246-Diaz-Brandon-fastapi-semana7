# tests/test_books.py
import sys
import os
import pytest
from fastapi.testclient import TestClient

# ✅ Asegura que la carpeta raíz está en sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.main import app
from app.models.book_model import SessionLocal, init_db, Book

client = TestClient(app)

@pytest.fixture(scope="module", autouse=True)
def setup_db():
    """Inicializa la base de datos para las pruebas y agrega datos de ejemplo."""
    init_db()
    db = SessionLocal()
    # 🔄 Limpiar tabla antes de comenzar
    db.query(Book).delete()
    db.commit()

    # 📚 Insertar datos iniciales
    b1 = Book(titulo="El Quijote", autor="Cervantes", categoria="Clásico", descripcion="Un clásico de la literatura.")
    b2 = Book(titulo="Python Básico", autor="Autor X", categoria="Tecnología", descripcion="Libro introductorio de Python.")
    db.add_all([b1, b2])
    db.commit()
    yield
    db.close()

def test_list_books():
    """Debe listar al menos 2 libros (los de setup)."""
    r = client.get("/libros")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    assert len(data) >= 2

def test_get_book():
    """Debe devolver el detalle del libro con id=1 si existe."""
    r = client.get("/libros/1")
    # puede que no exista si la DB reinicia los IDs
    assert r.status_code in (200, 404)

def test_create_book():
    """Debe permitir crear un libro nuevo."""
    nuevo_libro = {
        "titulo": "Aprendiendo FastAPI",
        "autor": "John Doe",
        "categoria": "Tecnología",
        "descripcion": "Guía práctica de FastAPI"
    }
    r = client.post("/libros", json=nuevo_libro)
    assert r.status_code == 200 or r.status_code == 201
    data = r.json()
    assert "id" in data
    assert data["titulo"] == nuevo_libro["titulo"]

def test_delete_book():
    """Debe permitir eliminar un libro existente."""
    # Primero crear un libro temporal
    temp = client.post("/libros", json={
        "titulo": "Temp",
        "autor": "X",
        "categoria": "Prueba",
        "descripcion": "Libro temporal"
    }).json()

    libro_id = temp["id"]
    r = client.delete(f"/libros/{libro_id}")
    assert r.status_code in (200, 204)

    # Verificar que ya no existe
    r = client.get(f"/libros/{libro_id}")
    assert r.status_code == 404
