from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List


# ============================================================
# MODELOS
# ============================================================

class PeliculaBase(BaseModel):
    titulo: str = Field(..., example="El Rey León", description="Título de la película.")
    genero: str = Field(..., example="Animación", description="Género principal de la película.")
    anio: int = Field(..., example=1994, description="Año de estreno.")
    duracion: int = Field(..., example=88, description="Duración en minutos.")
    puntuacion: float = Field(..., example=8.5, description="Puntuación de la película.")


class Pelicula(PeliculaBase):
    id: int = Field(..., example=1, description="Identificador único de la película.")


class PeliculaCreate(PeliculaBase):
    """
    Modelo para crear una película.
    El cliente NO envía id.
    El servidor asigna el id automáticamente.
    """
    pass


# ============================================================
# DATOS
# ============================================================

peliculas: List[Pelicula] = [
    Pelicula(id=1, titulo="El Rey León", genero="Animación", anio=1994, duracion=88, puntuacion=8.5),
    Pelicula(id=2, titulo="Toy Story", genero="Animación", anio=1995, duracion=81, puntuacion=8.3),
    Pelicula(id=3, titulo="Buscando a Nemo", genero="Animación", anio=2003, duracion=100, puntuacion=8.2),
    Pelicula(id=4, titulo="Piratas del Caribe", genero="Aventura", anio=2003, duracion=143, puntuacion=8.1),
    Pelicula(id=5, titulo="Jurassic Park", genero="Aventura", anio=1993, duracion=127, puntuacion=8.2),
    Pelicula(id=6, titulo="El Señor de los Anillos", genero="Fantasía", anio=2001, duracion=178, puntuacion=8.8),
    Pelicula(id=7, titulo="Harry Potter y la piedra filosofal", genero="Fantasía", anio=2001, duracion=152, puntuacion=7.6),
    Pelicula(id=8, titulo="Spider-Man", genero="Acción", anio=2002, duracion=121, puntuacion=7.4),
    Pelicula(id=9, titulo="Los Increíbles", genero="Animación", anio=2004, duracion=115, puntuacion=8.0),
    Pelicula(id=10, titulo="Coco", genero="Animación", anio=2017, duracion=105, puntuacion=8.4),
    Pelicula(id=11, titulo="Gladiator", genero="Acción", anio=2000, duracion=155, puntuacion=8.5),
    Pelicula(id=12, titulo="Shrek", genero="Animación", anio=2001, duracion=90, puntuacion=7.9),
    Pelicula(id=13, titulo="Monstruos S.A.", genero="Animación", anio=2001, duracion=92, puntuacion=8.1),
    Pelicula(id=14, titulo="Avatar", genero="Ciencia ficción", anio=2009, duracion=162, puntuacion=7.9),
    Pelicula(id=15, titulo="Matrix", genero="Ciencia ficción", anio=1999, duracion=136, puntuacion=8.7),
]


# ============================================================
# FASTAPI + CORS + SWAGGER
# ============================================================

app = FastAPI(
    title="API Películas - Examen DWEC",
    description=(
        "API para el examen de recuperación final de Desarrollo Web en Entorno Cliente.\n\n"
        "Permite consultar películas desde React usando fetch.\n\n"
        "Incluye endpoints GET para consultar datos, POST para añadir una película "
        "y DELETE para eliminar una película por id."
    ),
    version="1.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=False,
)


# ============================================================
# FUNCIONES AUXILIARES
# ============================================================

def buscar_por_id(id_pelicula: int) -> Pelicula:
    for pelicula in peliculas:
        if pelicula.id == id_pelicula:
            return pelicula

    raise HTTPException(status_code=404, detail="Película no encontrada.")


def generar_nuevo_id() -> int:
    if len(peliculas) == 0:
        return 1

    return max(pelicula.id for pelicula in peliculas) + 1


# ============================================================
# ENDPOINTS
# ============================================================

@app.get(
    "/",
    tags=["Información"],
    summary="Información general de la API",
    description="Devuelve un mensaje de estado y los endpoints disponibles.",
)
def root():
    return {
        "mensaje": "API de películas funcionando correctamente",
        "docs": "/docs",
        "redoc": "/redoc",
        "endpoints": {
            "listar_todas": "GET /peliculas",
            "crear_pelicula": "POST /peliculas",
            "peliculas_animacion": "GET /peliculas/genero/animacion",
            "mejor_valoradas": "GET /peliculas/mejor-valoradas",
            "buscar_por_titulo": "GET /peliculas/buscar/{titulo}",
            "eliminar_por_id": "DELETE /peliculas/{id_pelicula}"
        }
    }


@app.get(
    "/peliculas",
    tags=["Películas"],
    summary="Listar todas las películas",
    description="Devuelve una lista con todas las películas disponibles.",
    response_model=List[Pelicula],
)
def listar_peliculas():
    return peliculas


@app.post(
    "/peliculas",
    tags=["Películas"],
    summary="Añadir una película",
    description=(
        "Añade una nueva película al listado.\n\n"
        "El cliente debe enviar título, género, año, duración y puntuación.\n"
        "El servidor asigna automáticamente el id."
    ),
    response_model=Pelicula,
    status_code=201,
)
def crear_pelicula(nueva_pelicula: PeliculaCreate):
    pelicula = Pelicula(
        id=generar_nuevo_id(),
        **nueva_pelicula.dict()
    )

    peliculas.append(pelicula)
    return pelicula


@app.get(
    "/peliculas/genero/animacion",
    tags=["Películas"],
    summary="Listar películas de animación",
    description="Devuelve una lista con las películas cuyo género sea Animación.",
    response_model=List[Pelicula],
)
def listar_peliculas_animacion():
    resultado: List[Pelicula] = []

    for pelicula in peliculas:
        if pelicula.genero.lower() == "animación":
            resultado.append(pelicula)

    return resultado


@app.get(
    "/peliculas/mejor-valoradas",
    tags=["Películas"],
    summary="Listar películas mejor valoradas",
    description="Devuelve una lista con las películas cuya puntuación sea igual o superior a 8.3.",
    response_model=List[Pelicula],
)
def listar_mejor_valoradas():
    resultado: List[Pelicula] = []

    for pelicula in peliculas:
        if pelicula.puntuacion >= 8.3:
            resultado.append(pelicula)

    return resultado


@app.get(
    "/peliculas/buscar/{titulo}",
    tags=["Películas"],
    summary="Buscar películas por título",
    description=(
        "Devuelve una lista con las películas cuyo título contenga el texto indicado.\n\n"
        "La búsqueda no distingue entre mayúsculas y minúsculas.\n\n"
        "Si no encuentra ninguna película, devuelve una lista vacía."
    ),
    response_model=List[Pelicula],
)
def buscar_pelicula(titulo: str):
    resultado: List[Pelicula] = []
    texto = titulo.strip().lower()

    for pelicula in peliculas:
        if texto in pelicula.titulo.lower():
            resultado.append(pelicula)

    return resultado


@app.delete(
    "/peliculas/{id_pelicula}",
    tags=["Películas"],
    summary="Eliminar una película por id",
    description=(
        "Elimina una película del listado usando su id.\n\n"
        "Si la película existe, se elimina y se devuelve un mensaje de confirmación.\n"
        "Si la película no existe, devuelve error 404."
    ),
)
def eliminar_pelicula(id_pelicula: int):
    pelicula = buscar_por_id(id_pelicula)
    peliculas.remove(pelicula)

    return {
        "mensaje": "Película eliminada correctamente",
        "id_eliminado": id_pelicula
    }


# ============================================================
# ARRANQUE LOCAL
# ============================================================
# uvicorn main:app --host 0.0.0.0 --port 8000 --reload
