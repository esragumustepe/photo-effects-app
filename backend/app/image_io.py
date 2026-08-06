"""Görüntü okuma/yazma yardımcıları.

FastAPI'den gelen ham byte dizisini OpenCV'nin çalıştığı NumPy dizisine,
ve işlenmiş NumPy dizisini tekrar tarayıcıya/mobil uygulamaya gönderilecek
byte dizisine çevirir.
"""

import cv2
import numpy as np


def bytes_to_image(data: bytes) -> np.ndarray:
    """Ham dosya byte'larını BGR NumPy dizisine çevirir."""
    array = np.frombuffer(data, dtype=np.uint8)
    image = cv2.imdecode(array, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Görüntü çözümlenemedi. Dosya bozuk veya desteklenmeyen formatta olabilir.")
    return image


def image_to_bytes(image: np.ndarray, ext: str = ".jpg", quality: int = 90) -> bytes:
    """BGR NumPy dizisini belirtilen formatta byte dizisine çevirir."""
    params = []
    if ext.lower() in (".jpg", ".jpeg"):
        params = [cv2.IMWRITE_JPEG_QUALITY, quality]
    success, buffer = cv2.imencode(ext, image, params)
    if not success:
        raise ValueError("Görüntü kodlanamadı.")
    return buffer.tobytes()