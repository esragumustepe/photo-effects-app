"""
Fotoğraf efektleri motoru.

Bu modül iki tip efekt sunar:
1. Hazır filtreler: cartoon, sepia, pencil_sketch, negative
2. Manuel ayarlar: brightness, contrast, saturation, blur, sharpen

Tüm fonksiyonlar girdi ve çıktı olarak BGR formatında bir NumPy dizisi kullanır.
"""

import cv2
import numpy as np


def apply_cartoon(image: np.ndarray, num_colors: int = 8, edge_thickness: int = 9) -> np.ndarray:
    """Görüntüyü karikatür/çizgi film görünümüne çevirir."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    gray_blur = cv2.medianBlur(gray, 5)
    edges = cv2.adaptiveThreshold(
        gray_blur, 255,
        cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY,
        blockSize=edge_thickness, C=2,
    )

    data = image.reshape((-1, 3)).astype(np.float32)
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 0.5)
    _, labels, centers = cv2.kmeans(
        data, num_colors, None, criteria, 3, cv2.KMEANS_RANDOM_CENTERS
    )
    centers = np.uint8(centers)
    quantized = centers[labels.flatten()].reshape(image.shape)

    smoothed = quantized
    for _ in range(2):
        smoothed = cv2.bilateralFilter(smoothed, d=9, sigmaColor=200, sigmaSpace=200)

    edges_colored = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
    cartoon = cv2.bitwise_and(smoothed, edges_colored)
    return cartoon


def apply_sepia(image: np.ndarray) -> np.ndarray:
    """Görüntüye klasik sepya (kahverengi tonlama) efekti uygular."""
    kernel = np.array([
        [0.272, 0.534, 0.131],
        [0.349, 0.686, 0.168],
        [0.393, 0.769, 0.189],
    ])
    sepia = cv2.transform(image, kernel)
    sepia = np.clip(sepia, 0, 255).astype(np.uint8)
    return sepia


def apply_pencil_sketch(image: np.ndarray, color: bool = False) -> np.ndarray:
    """Görüntüyü kalem çizimi görünümüne çevirir."""
    gray_sketch, color_sketch = cv2.pencilSketch(
        image, sigma_s=60, sigma_r=0.07, shade_factor=0.05
    )
    if color:
        return color_sketch
    return cv2.cvtColor(gray_sketch, cv2.COLOR_GRAY2BGR)


def apply_negative(image: np.ndarray) -> np.ndarray:
    """Görüntünün renklerini tersine çevirir (negatif fotoğraf efekti)."""
    return cv2.bitwise_not(image)


def adjust_brightness_contrast(
    image: np.ndarray, brightness: float = 0.0, contrast: float = 0.0
) -> np.ndarray:
    """Parlaklık ve kontrastı ayarlar. İkisi de -100..100 arası."""
    alpha = 1.0 + (contrast / 100.0)
    beta = brightness
    return cv2.convertScaleAbs(image, alpha=alpha, beta=beta)


def adjust_saturation(image: np.ndarray, saturation: float = 0.0) -> np.ndarray:
    """Doygunluğu HSV renk uzayı üzerinden ayarlar. -100..100 arası."""
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype(np.float32)
    factor = 1.0 + (saturation / 100.0)
    hsv[:, :, 1] = np.clip(hsv[:, :, 1] * factor, 0, 255)
    hsv = hsv.astype(np.uint8)
    return cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)


def adjust_blur(image: np.ndarray, amount: int = 0) -> np.ndarray:
    """Gaussian blur uygular. 0..20 arası."""
    if amount <= 0:
        return image
    ksize = amount * 2 + 1
    return cv2.GaussianBlur(image, (ksize, ksize), 0)


def adjust_sharpen(image: np.ndarray, amount: float = 0.0) -> np.ndarray:
    """Keskinlik (unsharp mask tekniği ile) uygular. 0..100 arası."""
    if amount <= 0:
        return image
    blurred = cv2.GaussianBlur(image, (0, 0), sigmaX=3)
    strength = amount / 100.0
    sharpened = cv2.addWeighted(image, 1 + strength, blurred, -strength, 0)
    return sharpened


PRESET_FILTERS = {
    "cartoon": apply_cartoon,
    "sepia": apply_sepia,
    "pencil_sketch": apply_pencil_sketch,
    "negative": apply_negative,
}

ADJUSTMENTS = {
    "brightness_contrast": adjust_brightness_contrast,
    "saturation": adjust_saturation,
    "blur": adjust_blur,
    "sharpen": adjust_sharpen,
}