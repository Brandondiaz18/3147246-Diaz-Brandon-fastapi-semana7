# app/routers/book_routes.py
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from typing import List, Optional
from sqlalchemy.orm import Session
from ..models.book_model import SessionLocal, Book
from ..cache.book_cache import (
    get_cached_list,
    set_cached_list,
    get_cached_detail,
    set_cached_detail,
    invalidate_book_caches
)

router = APIRouter()

# 🔑 Dependencia para obtener sesión de DB
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# 📚 GET: Listar libros
@router.get("/libros", response_model=List[dict])
def list_books(q: Optional[str] = Query(None), skip: int = 0, limit: int = 20, db: Session = Depends(get_db)):
    # Intentar obtener del cache
    cache_key_suffix = f":q={q}:s={skip}:l={limit}"
    cached = get_cached_list(cache_key_suffix)
    if cached:
        return cached

    query = db.query(Book).filter(Book.disponible == True)
    if q:
        like = f"%{q}%"
        query = query.filter(
            (Book.titulo.ilike(like)) |
            (Book.autor.ilike(like)) |
            (Book.categoria.ilike(like))
        )
    results = query.offset(skip).limit(limit).all()
    payload = [
        {
            "id": b.id,
            "titulo": b.titulo,
            "autor": b.autor,
            "categoria": b.categoria,
            "descripcion": b.descripcion,
            "disponible": b.disponible
        } for b in results
    ]
    set_cached_list(payload, ttl=300, key_suffix=cache_key_suffix)
    return payload

# 📚 GET: Obtener libro por ID
@router.get("/libros/{book_id}", response_model=dict)
def get_book(book_id: int, db: Session = Depends(get_db)):
    cached = get_cached_detail(book_id)
    if cached:
        return cached

    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    payload = {
        "id": book.id,
        "titulo": book.titulo,
        "autor": book.autor,
        "categoria": book.categoria,
        "descripcion": book.descripcion,
        "disponible": book.disponible
    }
    set_cached_detail(book_id, payload, ttl=600)
    return payload

# 🆕 POST: Crear libro
@router.post("/libros", response_model=dict)
def create_book(payload: dict, db: Session = Depends(get_db)):
    b = Book(
        titulo=payload.get("titulo"),
        autor=payload.get("autor"),
        categoria=payload.get("categoria"),
        descripcion=payload.get("descripcion"),
        disponible=payload.get("disponible", True)
    )
    db.add(b)
    db.commit()
    db.refresh(b)

    # invalidar caches relacionados
    invalidate_book_caches()

    # ✅ Devolver todos los datos para que el test pueda verificarlos
    return {
        "id": b.id,
        "titulo": b.titulo,
        "autor": b.autor,
        "categoria": b.categoria,
        "descripcion": b.descripcion,
        "disponible": b.disponible
    }

# 🗑️ DELETE: Eliminar libro
@router.delete("/libros/{book_id}", status_code=204)
def delete_book(book_id: int, db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    db.delete(book)
    db.commit()

    # invalidar caches relacionados
    invalidate_book_caches()

    return Response(status_code=204)

@router.put("/libros/{book_id}", response_model=dict)
def update_book(book_id: int, payload: dict, db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    # Actualiza los campos enviados en el payload
    for key, value in payload.items():
        if hasattr(book, key):
            setattr(book, key, value)

    db.commit()
    db.refresh(book)

    # invalidar caches relacionados
    invalidate_book_caches()

    return {
        "id": book.id,
        "titulo": book.titulo,
        "autor": book.autor,
        "categoria": book.categoria,
        "descripcion": book.descripcion,
        "disponible": book.disponible
    }
