from fastapi import FastAPI
from veterinario_fastapi import router

# Crear la instancia principal de la aplicación FastAPI
app = FastAPI()
# Registra el router importado. Todas las rutas con prefix definidas en el router quedan disponibles bajo app.
app.include_router(router)

# Decorador que define una ruta HTTP GET para la ruta raíz /.
@app.get("/")
# Define la función asíncrona que se ejecuta cuando se solicita /
async def root():
    return {"message": "Sistema de Veterinarios activo"}
