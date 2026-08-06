from pydantic import BaseModel, Field


class AdjustmentRequest(BaseModel):
    """Manuel ayar sliderlarının değerlerini taşıyan model.

    Tüm alanlar opsiyoneldir — sadece kullanıcının değiştirdiği slider'lar
    gönderilir, geri kalanı varsayılan (etkisiz) değerde kalır.
    """

    brightness: float = Field(0.0, ge=-100, le=100, description="Parlaklık, -100..100")
    contrast: float = Field(0.0, ge=-100, le=100, description="Kontrast, -100..100")
    saturation: float = Field(0.0, ge=-100, le=100, description="Doygunluk, -100..100")
    blur: int = Field(0, ge=0, le=20, description="Bulanıklık miktarı, 0..20")
    sharpen: float = Field(0.0, ge=0, le=100, description="Keskinlik, 0..100")


class FilterInfo(BaseModel):
    id: str
    label: str


class FilterListResponse(BaseModel):
    presets: list[FilterInfo]