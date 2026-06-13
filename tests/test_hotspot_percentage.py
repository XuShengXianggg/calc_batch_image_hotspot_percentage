"""Tests for calc_batch_image_hotspot_percentage."""

from pathlib import Path

import numpy as np
import pytest

from calc_batch_image_hotspot_percentage import calc_batch_image_hotspot_percentage


def _write_geotiff(path: Path, array: np.ndarray, dtype: str = "float32") -> str:
    rasterio = pytest.importorskip("rasterio")
    from rasterio.transform import from_origin

    array = np.asarray(array, dtype=dtype)
    profile = {
        "driver": "GTiff",
        "height": array.shape[0],
        "width": array.shape[1],
        "count": 1,
        "dtype": dtype,
        "transform": from_origin(0, array.shape[0], 1, 1),
    }
    with rasterio.open(path, "w", **profile) as dataset:
        dataset.write(array, 1)
    return str(path)


def test_calc_batch_image_hotspot_percentage(tmp_path):
    pytest.importorskip("rasterio")

    path_a = _write_geotiff(
        tmp_path / "a.tif",
        np.array([[1.0, 2.0], [3.0, 4.0]], dtype="float32"),
    )
    path_b = _write_geotiff(
        tmp_path / "b.tif",
        np.array([[1.0, 1.0], [1.0, 1.0]], dtype="float32"),
    )

    percentages = calc_batch_image_hotspot_percentage([path_a, path_b], threshold=2.5)

    assert percentages == pytest.approx([0.5, 0.0])


def test_calc_batch_image_hotspot_percentage_uint8(tmp_path):
    pytest.importorskip("rasterio")

    path = _write_geotiff(
        tmp_path / "scaled.tif",
        np.array([[0.0, 50.0], [100.0, 150.0]], dtype="float32"),
    )

    percentage = calc_batch_image_hotspot_percentage([path], threshold=127.5, uint8=True)[0]

    assert percentage == pytest.approx(0.5)


def test_missing_file_raises_file_not_found_error(tmp_path):
    pytest.importorskip("rasterio")

    missing = tmp_path / "missing.tif"

    with pytest.raises(FileNotFoundError):
        calc_batch_image_hotspot_percentage([str(missing)], threshold=1.0)
