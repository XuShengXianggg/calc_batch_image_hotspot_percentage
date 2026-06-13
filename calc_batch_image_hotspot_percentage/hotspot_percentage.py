"""Hotspot percentage helpers for GeoTIFF rasters."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import rasterio


def _read_image(file_path: str) -> np.ndarray:
    """Read a GeoTIFF as a numpy array.

    Single-band arrays have shape ``(H, W)``; multi-band arrays have shape
    ``(H, W, C)``.
    """
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"No such file: {file_path}")

    with rasterio.open(file_path) as dataset:
        if dataset.count == 1:
            return dataset.read(1)

        bands = [dataset.read(index) for index in range(1, dataset.count + 1)]
        stacked = np.stack(bands, axis=0)
        return np.transpose(stacked, (1, 2, 0))


def _read_image_uint8(file_path: str) -> np.ndarray:
    """Read a GeoTIFF and min-max stretch it to ``uint8`` in ``[0, 255]``."""
    image = _read_image(file_path).astype(np.float32)
    min_val = float(np.min(image))
    max_val = float(np.max(image))

    if max_val > min_val:
        stretched = (image - min_val) / (max_val - min_val) * 255.0
    else:
        stretched = np.zeros_like(image)

    return stretched.astype(np.uint8)


def calc_single_image_hotspot_percentage(
    file_path: str,
    threshold: float,
    uint8: bool = False,
) -> float:
    """Compute hotspot percentage of a single GeoTIFF.

    Args:
        file_path: Path to the input GeoTIFF.
        threshold: Pixels with values strictly greater than this threshold are
            counted as hotspots.
        uint8: If ``True``, min-max stretch the image to ``uint8`` before
            computing the percentage.

    Returns:
        Fraction of valid (non-NaN) pixels above the threshold, in ``[0.0, 1.0]``.

    Raises:
        FileNotFoundError: If ``file_path`` does not exist.
        ValueError: If the raster contains no pixels.
    """
    if uint8:
        image = _read_image_uint8(file_path)
    else:
        image = _read_image(file_path)

    if image.size == 0:
        raise ValueError("Input image is empty")

    flat = image.flatten()
    flat = np.where(np.isinf(flat), np.nan, flat)
    valid_pixels = flat[~np.isnan(flat)]

    if len(valid_pixels) == 0:
        return 0.0

    hotspot_pixels = valid_pixels[valid_pixels > threshold]
    return float(len(hotspot_pixels) / len(valid_pixels))


def calc_batch_image_hotspot_percentage(
    file_list: list[str],
    threshold: float,
    uint8: bool = False,
) -> list[float]:
    """Compute hotspot percentages for a batch of GeoTIFFs.

    For each raster, counts pixels with values strictly greater than
    ``threshold`` and divides by the number of valid (non-NaN) pixels.

    Args:
        file_list: Paths to input GeoTIFF files.
        threshold: Hotspot threshold; pixels with values **>** ``threshold``
            are counted.
        uint8: If ``True``, min-max stretch each image to ``uint8`` before
            computing the percentage.

    Returns:
        Hotspot fraction for each input GeoTIFF, in ``[0.0, 1.0]``, in the
        same order as ``file_list``.

    Raises:
        FileNotFoundError: If any path in ``file_list`` does not exist.
        ValueError: If any raster contains no pixels.
    """
    return [
        calc_single_image_hotspot_percentage(file_path, threshold, uint8)
        for file_path in file_list
    ]
