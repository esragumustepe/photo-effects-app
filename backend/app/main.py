from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import effects

app = FastAPI(
    title="Fotoğraf Efektleri API",
    description="Full-stack mobil uygulama için görüntü işleme API'si.",
    version="0.1.0",
)

# Geliştirme aşamasında React Native / Expo uygulamasının farklı bir origin'den
# istek atabilmesi için CORS'u açıyoruz.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(effects.router)


@app.get("/health")
def health_check() -> dict:
    """Servisin ayakta olup olmadığını kontrol etmek için basit bir endpoint."""
    return {"status": "ok"}