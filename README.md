# calc-batch-image-hotspot-percentage

Compute the fraction of pixels above a threshold for each GeoTIFF in a batch.

## Installation

```bash
pip install -e .
```

## Usage

```python
from calc_batch_image_hotspot_percentage import calc_batch_image_hotspot_percentage

percentages = calc_batch_image_hotspot_percentage(
    ["image_a.tif", "image_b.tif"],
    threshold=300.0,
)
print(percentages)  # e.g. [0.125, 0.0] — list[float] in [0.0, 1.0]
```

Each value is the hotspot fraction: count of valid pixels strictly greater than `threshold`, divided by the count of valid (non-NaN) pixels.

## API

### `calc_batch_image_hotspot_percentage(file_list, threshold, uint8=False)`

**Parameters**

| Name | Type | Description |
|------|------|-------------|
| `file_list` | `list[str]` | Paths to input GeoTIFF files. |
| `threshold` | `float` | Hotspot threshold; pixels with values **>** `threshold` are counted. |
| `uint8` | `bool` | If `True`, min-max stretch each image to `uint8` in `[0, 255]` before computing. Default: `False`. |

**Returns**

- `list[float]` — One hotspot fraction per input GeoTIFF, each in `[0.0, 1.0]`, in the same order as `file_list`.

**Raises**

- `FileNotFoundError` — A path in `file_list` does not exist.
- `ValueError` — A raster contains no pixels.

## Requirements

- Python >= 3.10
- numpy
- rasterio

## License

MIT
