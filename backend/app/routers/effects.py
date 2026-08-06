from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import Response

from app import filters
from app.image_io import bytes_to_image, image_to_bytes
from app.schemas import AdjustmentRequest, FilterInfo, FilterListResponse

router = APIRouter(prefix="/effects", tags=["effects"])

# Hazır filtrelerin kullanıcıya gösterilecek okunabilir isimleri
PRESET_LABELS = {
    "cartoon": "Karikatür",
    "sepia": "Sepya",
    "pencil_sketch": "Kalem çizimi",
    "negative": "Negatif",
}


@router.get("/presets", response_model=FilterListResponse)
def list_presets() -> FilterListResponse:
    """Uygulamada gösterilecek hazır filtre listesini döndürür."""
    return FilterListResponse(
        presets=[
            FilterInfo(id=key, label=PRESET_LABELS[key])
            for key in filters.PRESET_FILTERS
        ]
    )


@router.post("/presets/{filter_id}")
async def apply_preset(filter_id: str, file: UploadFile = File(...)) -> Response:
    """Yüklenen fotoğrafa hazır bir filtre uygular ve sonucu JPEG olarak döndürür."""
    if filter_id not in filters.PRESET_FILTERS:
        raise HTTPException(status_code=404, detail=f"'{filter_id}' isimli bir filtre yok")

    raw = await file.read()
    try:
        image = bytes_to_image(raw)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    filter_fn = filters.PRESET_FILTERS[filter_id]
    result = filter_fn(image)
    output = image_to_bytes(result)
    return Response(content=output, media_type="image/jpeg")


@router.post("/adjust")
async def apply_adjustments(
    brightness: float = 0.0,
    contrast: float = 0.0,
    saturation: float = 0.0,
    blur: int = 0,
    sharpen: float = 0.0,
    file: UploadFile = File(...),
) -> Response:
    """Yüklenen fotoğrafa manuel ayarları sırayla uygular ve sonucu JPEG olarak döndürür."""
    adjustment = AdjustmentRequest(
        brightness=brightness,
        contrast=contrast,
        saturation=saturation,
        blur=blur,
        sharpen=sharpen,
    )

    raw = await file.read()
    try:
        image = bytes_to_image(raw)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    result = filters.adjust_brightness_contrast(
        image, brightness=adjustment.brightness, contrast=adjustment.contrast
    )
    result = filters.adjust_saturation(result, saturation=adjustment.saturation)
    result = filters.adjust_blur(result, amount=adjustment.blur)
    result = filters.adjust_sharpen(result, amount=adjustment.sharpen)

    output = image_to_bytes(result)
    return Response(content=output, media_type="image/jpeg")