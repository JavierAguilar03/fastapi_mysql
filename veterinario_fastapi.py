from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import mysql.connector
from dotenv import load_dotenv
import os
load_dotenv()  # carga las variables del .env


router = APIRouter(prefix="/veterinarios")

# ---------------------- MODELO ----------------------
class Veterinario(BaseModel):
    """Define el modelo de datos Veterinario que hereda de BaseModel."""
    id: int
    nombre: str
    especialidad: str
    telefono: str
    email: str

# ---------------------- Base de Datos ----------------------
class VeterinarioBDD:
    """clase responsable de interactuar con la base de datos"""
    def __init__(self, host="localhost", user="root", password="", database="veterinaria_bdd"):
        self.config = {
            "host": host,
            "user": user,
            "password": password,
            "database": database
        }
        self._crear_tabla() 

    def _get_connection(self):
        return mysql.connector.connect(**self.config)

    def _crear_tabla(self):
        """Método que crea la tabla si no existe."""
        conn = self._get_connection() # Abre una conexión.
        cursor = conn.cursor() # Crea un cursor para ejecutar sentencias SQL.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS veterinarios (
                id INT PRIMARY KEY,
                nombre VARCHAR(100),
                especialidad VARCHAR(100),
                telefono VARCHAR(50),
                email VARCHAR(100)
            )
        """)
        conn.commit()
        conn.close() # Cierra la conexión

    def create(self, veterinario: Veterinario):
        """Método que inserta un nuevo registro en la tabla."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO veterinarios (id, nombre, especialidad, telefono, email)
            VALUES (%s, %s, %s, %s, %s)
        """, (veterinario.id, veterinario.nombre, veterinario.especialidad, veterinario.telefono, veterinario.email))
        conn.commit()
        conn.close()

    def update(self, veterinario: Veterinario):
        """Método que actualiza un registro existente por id."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE veterinarios
            SET nombre=%s, especialidad=%s, telefono=%s, email=%s
            WHERE id=%s
        """, (veterinario.nombre, veterinario.especialidad, veterinario.telefono, veterinario.email, veterinario.id))
        conn.commit()
        if cursor.rowcount == 0:
            conn.close()
            raise HTTPException(status_code=404, detail="Veterinario no encontrado")
        conn.close()

    def get_all(self):
        "Método que obtiene todos los veterinarios."
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, nombre, especialidad, telefono, email FROM veterinarios")
        rows = cursor.fetchall()
        conn.close()
        return [Veterinario(id=r[0], nombre=r[1], especialidad=r[2], telefono=r[3], email=r[4]) for r in rows]

    def get_by_id(self, v_id: int):
        """Método que obtiene un veterinario por su id."""
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, nombre, especialidad, telefono, email FROM veterinarios WHERE id=%s", (v_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return Veterinario(id=row[0], nombre=row[1], especialidad=row[2], telefono=row[3], email=row[4])
        raise HTTPException(status_code=404, detail="Veterinario no encontrado")

# ---------------------- SERVICIO ----------------------
class VeterinarioService:
    def __init__(self, BDD: VeterinarioBDD):
        self.BDD = BDD

    def create_veterinario(self, veterinario: Veterinario):
        self.BDD.create(veterinario)
        return veterinario

    def update_veterinario(self, veterinario: Veterinario):
        self.BDD.update(veterinario)
        return veterinario

    def get_all_veterinarios(self):
        return self.BDD.get_all()

    def get_veterinario_by_id(self, v_id: int):
        return self.BDD.get_by_id(v_id)

# ---------------------- CONTROLADOR ----------------------
DB = VeterinarioBDD(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)
service = VeterinarioService(DB)

@router.post("/create") #Define la ruta POST /veterinarios/create para crear veterinario.
async def create_veterinario(veterinario: Veterinario):
    return service.create_veterinario(veterinario)

@router.post("/update") # Define la ruta POST /veterinarios/update para actualizar veterinario.
async def update_veterinario(veterinario: Veterinario):
    return service.update_veterinario(veterinario)

@router.get("/all") # Define la ruta GET /veterinarios/all para obtener todos los veterinarios.
async def get_veterinarios():
    return service.get_all_veterinarios()

@router.get("/v_id={v_id}") # Define la ruta GET /veterinarios/v_id={v_id} que acepta v_id en la ruta.
async def get_veterinario_by_id(v_id: int):
    return service.get_veterinario_by_id(v_id)
