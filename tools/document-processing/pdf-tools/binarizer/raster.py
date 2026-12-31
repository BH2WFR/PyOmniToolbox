"""Threshold and encode image layers without mutating PDF objects."""

from contextlib import ExitStack
from dataclasses import replace
from functools import partial
import math

import cv2
import numpy as np
from numpy.typing import NDArray
from PIL import Image, ImageFilter

from ..common.image_stream import encode_bitonal
from . import jbig2, regions, shaded
from .preview_progress import PreviewProgress
from .settings import *
from .settings import _Processing, _BinarizeMode

_MAX_ENLARGED_CROP_PIXELS = 8_000_000
_RULE_PAPER_GRAY = 205
_RULE_MIN_COVERAGE = .85
_RULE_MAX_DEVIATION = 20
_RULE_MIN_CONTRAST = 40


def _lettering(crop: Image.Image) -> Image.Image:
    """Preserve light strokes inside dark badges as well as dark ink on paper."""
    rgb = np.asarray(crop.convert("RGB"))
    gray = np.asarray(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), dtype=np.uint8)
    chroma = rgb.max(axis=2) - rgb.min(axis=2)
    # JPEG color can bleed across a small counter. Luminance retains finer
    # detail, so only darken bright, strongly colored ink on light paper.
    local = np.asarray(cv2.GaussianBlur(gray, (0, 0), 1.5), dtype=np.int16)
    detail = gray - local
    values = gray + detail
    bright_ink = (chroma > 65) & (local >= 190) & (detail <= 0)
    values[bright_ink] -= chroma[bright_ink] // 2
    # Boost pale strokes and suppress compression noise in the surrounding fill.
    dark_fill = (local < 155) & (chroma > 35)
    values[dark_fill & (detail > 14)] += 40
    values[dark_fill & (detail <= 14) & (gray < 135)] = 0
    return Image.fromarray(values.clip(0, 255).astype(np.uint8))


def _enhance_crop(crop: Image.Image, region: regions._Region, scale: int) -> Image.Image:
    """Enlarge soft scans and sharpen at the source stroke scale before reducing colors."""
    if region.enlarge and scale > 1:
        scale = min(scale, max(1, math.isqrt(_MAX_ENLARGED_CROP_PIXELS // (crop.width * crop.height))))
    else:
        scale = 1
    if scale > 1:
        crop = crop.resize((crop.width * scale, crop.height * scale), Image.Resampling.LANCZOS)
    if region.sharpen:
        return crop.filter(ImageFilter.UnsharpMask(radius=.85 * scale, percent=region.sharpen, threshold=5))
    return crop


def _window_mean(values: NDArray[np.float64], window: int) -> NDArray[np.float64]:
    """Return valid square-window means using a strip-local integral image."""
    integral = np.pad(values, ((1, 0), (1, 0)), mode="constant")
    np.cumsum(integral, axis=0, out=integral)
    np.cumsum(integral, axis=1, out=integral)
    return (integral[window:, window:] - integral[:-window, window:]
            - integral[window:, :-window] + integral[:-window, :-window]) / (window * window)


def _sauvola(gray: Image.Image, window: int, k: float, preview: PreviewProgress | None = None) -> Image.Image:
    """Return a 1-bit Sauvola image, using reflected edges and bounded float strips.

    Input is an 8-bit grayscale image retained by the caller. R is fixed at 128.
    Strips include the entire neighborhood halo so boundaries introduce no seams.
    The caller owns the returned image. No images are written to disk.
    """
    values = np.asarray(gray, dtype=np.uint8)
    radius = window // 2
    padded = np.pad(values, ((radius, radius), (radius, radius)), mode="reflect")
    result = np.empty(values.shape, dtype=np.uint8)
    for start in range(0, gray.height, SAUVOLA_STRIP_ROWS):
        if preview:
            preview.update("Sauvola", start, gray.height)
        end = min(start + SAUVOLA_STRIP_ROWS, gray.height)
        strip = padded[start:end + window - 1].astype(np.float64)
        mean = _window_mean(strip, window)
        np.square(strip, out=strip)
        variance = np.maximum(_window_mean(strip, window) - mean * mean, 0)
        cutoff = mean * (1 + k * (np.sqrt(variance) / SAUVOLA_R - 1))
        result[start:end] = (values[start:end] > cutoff).astype(np.uint8) * 255
    if preview:
        preview.update("Sauvola", gray.height, gray.height)
    with Image.fromarray(result) as binary_gray:
        return binary_gray.convert("1", dither=Image.Dither.NONE)


def _restore_solid_rules(source: Image.Image, binary: Image.Image, window: int, scale: int) -> None:
    """Keep thick printed rules solid when a Sauvola window sees only ink.

    Find uniform interiors at the sampled resolution. Erosion separates thin
    connectors. Recover the ink at output resolution so edges and true gaps
    follow the scan even after enlargement.
    """
    min_width = max(7, window // 2)
    if min(source.size) < min_width:
        return
    pixels = np.asarray(source)
    mask = cv2.blur(pixels, (5, 5))
    # Segment at the paper boundary. Applying the ink cutoff to individual
    # pixels fragments faded bars before their mean tone can be measured.
    cv2.threshold(mask, _RULE_PAPER_GRAY, 255, cv2.THRESH_BINARY_INV, dst=mask)
    inset = min(3, min_width // 4)
    cv2.erode(mask, np.ones((2 * inset + 1,) * 2, np.uint8), dst=mask)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for contour in contours:
        x, y, width, height = cv2.boundingRect(contour)
        short, long = sorted((width, height))
        if short + 2 * inset < min_width or long < 2 * short:
            continue
        core = mask[y:y + height, x:x + width]
        if cv2.countNonZero(core) < _RULE_MIN_COVERAGE * core.size:
            continue
        # Require paper along both long edges. A patch of continuous gray
        # inside an illustration or a shaded background is not a printed rule.
        page, row, col = (pixels, y, x) if width >= height else (pixels.T, x, y)
        before, after = row - inset - 2, row + short + inset + 1
        if before < 0 or after >= len(page):
            continue
        paper = min(page[before, col:col + long].mean(), page[after, col:col + long].mean())
        if paper < _RULE_PAPER_GRAY:
            continue
        patch = pixels[y:y + height, x:x + width]
        smooth = cv2.blur(patch, (5, 5))
        mean, deviation = cv2.meanStdDev(smooth, mask=core)
        tone = mean.item()
        if paper - tone < _RULE_MIN_CONTRAST or deviation.item() > _RULE_MAX_DEVIATION:
            continue
        # Check the entire strip for lettering. Erosion excludes reversed
        # strokes from the core, but an isolated paper gap is still valid.
        peaks = smooth.max(axis=0 if width >= height else 1)
        if (smooth.min() < tone - _RULE_MIN_CONTRAST
                or np.count_nonzero(peaks > tone + _RULE_MIN_CONTRAST) > short):
            continue
        # Include the eroded margin, but only restore pixels closer to the
        # measured ink than to paper. No dilation crosses real breaks.
        left, top = max(0, x - inset), max(0, y - inset)
        strip = pixels[top:y + height + inset, left:x + width + inset]
        if scale > 1:
            strip = cv2.resize(strip, (strip.shape[1] * scale, strip.shape[0] * scale),
                               interpolation=cv2.INTER_LINEAR)
        with Image.fromarray(strip < (tone + paper) / 2) as ink:
            binary.paste(0, (left * scale, top * scale), ink)


def _smooth_texture(gray: Image.Image, threshold: int) -> Image.Image:
    """Smooth dense midtone screens, excluding paper, ink and narrow stroke bands."""
    pixels = np.asarray(gray)
    ink = (pixels < threshold).astype(np.uint8)
    cross = cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))
    edges = cv2.morphologyEx(ink, cv2.MORPH_GRADIENT, cross)
    # Broad concentrations of black/white transitions, not individual edges.
    window = (19, 19)
    dense = cv2.boxFilter(edges, cv2.CV_32F, window) > .43
    mask = cv2.morphologyEx(dense.astype(np.uint8), cv2.MORPH_OPEN, np.ones((15, 15), np.uint8))
    if not mask.any():
        return gray.copy()
    mask[cv2.boxFilter((pixels < 85).astype(np.uint8), cv2.CV_32F, window) > .04] = 0
    mask[cv2.boxFilter((pixels > 221).astype(np.uint8), cv2.CV_32F, window) > .08] = 0
    return Image.fromarray(np.where(mask, cv2.GaussianBlur(pixels, (5, 5), .9), pixels))


def _threshold_image(gray: Image.Image, threshold: int, processing: _Processing,
                     preview: PreviewProgress | None = None) -> Image.Image:
    """Vote in the output grid. Resolve 50% coverage at the native sample size."""
    with ExitStack() as stack:
        if processing.smooth_texture and processing.mode is _BinarizeMode.FIXED:
            gray = stack.enter_context(_smooth_texture(gray, threshold))
        scale = processing.supersampling
        if scale == 1:
            return _threshold_at_scale(gray, threshold, processing, preview)
        width, height = gray.size
        coverage = np.empty((height, width), dtype=np.uint8)
        with _threshold_at_scale(gray, threshold, processing, preview) as enlarged:
            # Convert aligned strips instead of expanding the entire bit plane to 8 bits.
            rows = max(1, 4_000_000 // (width * scale * scale))
            for y in range(0, height, rows):
                if preview:
                    preview.update("Combining samples", y, height)
                end = min(height, y + rows)
                box = (0, y * scale, enlarged.width, end * scale)
                with enlarged.crop(box) as band, band.convert("L") as samples:
                    cv2.resize(np.asarray(samples), (width, end - y), dst=coverage[y:end],
                               interpolation=cv2.INTER_AREA)
        # At the supported even factors (2 and 4), half white rounds to 128.
        white = coverage >= 128
        if scale % 2 == 0:
            ties = coverage == 128
            if ties.any():
                direct = replace(processing, supersampling=1)
                with _threshold_at_scale(gray, threshold, direct, preview) as original:
                    np.copyto(white, np.asarray(original), where=ties)
        return Image.fromarray(white)


def _threshold_at_scale(gray: Image.Image, threshold: int, processing: _Processing,
                        preview: PreviewProgress | None = None) -> Image.Image:
    """Threshold an internal Lanczos grid with scaled sharpening and Sauvola windows."""
    with ExitStack() as images:
        working = gray
        if processing.levels:
            span = processing.white_point - processing.black_point
            levels_lut = [round(max(0, min(GRAY_LEVELS - 1,
                (value - processing.black_point) * (GRAY_LEVELS - 1) / span)))
                for value in range(GRAY_LEVELS)]
            working = images.enter_context(working.point(levels_lut))
        sampled = working
        scale = processing.supersampling
        if scale > 1:
            if preview:
                preview.update(f"Supersampling {scale}×")
            working = images.enter_context(working.resize(
                (working.width * scale, working.height * scale), Image.Resampling.LANCZOS,
            ))
        if processing.sharpen:
            if preview:
                preview.update("Sharpening")
            working = images.enter_context(working.filter(ImageFilter.UnsharpMask(
                radius=processing.sharpen_radius * scale, percent=processing.sharpen_percent,
                threshold=SHARPEN_NOISE_THRESHOLD,
            )))
        if processing.mode is _BinarizeMode.SAUVOLA:
            window = processing.window * scale
            if window % 2 == 0:
                window += 1
            binary = _sauvola(working, window, processing.k, preview)
            _restore_solid_rules(sampled, binary, processing.window, scale)
            return binary
        if preview:
            preview.update("Thresholding")
        threshold_lut = [0 if value < threshold else 255 for value in range(GRAY_LEVELS)]
        return working.point(threshold_lut, mode="1")


def _output(layer: regions._Layer) -> str:
    """Report the filter selected by the encoder, including automatic compression."""
    codec = {"/JBIG2Decode": "JBIG2", "/FlateDecode": "Flate", "/DCTDecode": "JPEG", "/CCITTFaxDecode": "CCITT Group 4",
             "[/FlateDecode /CCITTFaxDecode]": "CCITT Group 4 + Flate"}.get(layer.stream.filters, layer.stream.filters)
    return f"{layer.bits}-bit · {codec}"


def _clean_shaded(crop: Image.Image, binary: Image.Image, target: regions._Box,
                  region: regions._Region) -> Image.Image:
    """Prepare a local one-bit replacement in text pixels, using the original tonal range."""
    assert region.shaded_mode is not None
    a, b, c, d = target
    with (crop.convert("L") as gray, gray.resize((c - a, d - b), Image.Resampling.LANCZOS) as resized,
          binary.crop(target) as original, original.convert("L") as fallback):
        values = shaded.clean(np.asarray(resized), np.asarray(fallback), binary.width / regions._ANALYSIS_WIDTH,
                              reverse=region.reversed, mode=region.shaded_mode, contrast=region.contrast,
                              stroke=region.stroke, rules=region.rules)
        return Image.fromarray(values).convert("1", dither=Image.Dither.NONE)


# A five-tap filter reaches two rows. Three earlier groups of neighbours
# can each propagate a decision by one more row.
_EDGE_STRIP_PIXELS = 1_000_000
_EDGE_HALO = 2 + 3


def _preserve_strokes(pixels: NDArray[np.uint8], proposal: NDArray[np.uint8],
                      positions: NDArray[np.int32], width: int) -> None:
    """Accept only contour moves that preserve strokes and holes at every threshold.

    Positions belong to a single non-touching group. Clip the eight neighbours
    to the interval crossed by each move. The minimum round trip from low to
    high and back has exactly two transitions at every intervening threshold.
    Any extra variation indicates a possible split, join or closed gap.
    """
    before, after = pixels[positions], proposal[positions]
    low, high = np.minimum(before, after), np.maximum(before, after)
    travel = np.zeros(positions.size, np.int16)
    dark = np.zeros(positions.size, np.uint8)
    light = np.zeros(positions.size, np.uint8)
    previous = np.clip(pixels[positions - width - 1], low, high)
    for offset in (-width, 1 - width, 1, width + 1, width, width - 1, -1, -width - 1):
        current = np.clip(pixels[positions + offset], low, high)
        travel += np.abs(current.astype(np.int16) - previous)
        dark += current == low
        light += current == high
        previous = current
    # Require two neighbours on each side to retain stroke tips and tiny dots.
    safe = (dark >= 2) & (light >= 2) & (travel == 2 * (high.astype(np.int16) - low))
    pixels[positions[safe]] = after[safe]


def _smooth_bitonal_edges(white: NDArray[np.uint8], limit: int, row_offset: int,
                          processing: _Processing) -> NDArray[np.uint8]:
    """Smooth mixed pixels along clear edges before applying the ink threshold."""
    # A strong horizontal difference indicates a vertical edge. Leave corners,
    # diagonal strokes and solid pixels at their measured area coverage.
    dx = cv2.convertScaleAbs(cv2.Sobel(white, cv2.CV_16S, 1, 0, ksize=1))
    dy = cv2.convertScaleAbs(cv2.Sobel(white, cv2.CV_16S, 0, 1, ksize=1))
    eligible = cv2.inRange(white, 1, 254)
    cv2.bitwise_and(eligible, cv2.compare(cv2.max(dx, dy), processing.edge_contrast, cv2.CMP_GE), eligible)
    cv2.bitwise_and(eligible, cv2.compare(cv2.absdiff(dx, dy), processing.edge_dominance, cv2.CMP_GE), eligible)
    eligible[[0, -1], :] = 0
    eligible[:, [0, -1]] = 0
    if not cv2.countNonZero(eligible):
        return np.asarray(cv2.compare(white, limit, cv2.CMP_GT), dtype=np.uint8)

    along = cv2.GaussianBlur(white, (1, 5), processing.edge_sigma)
    cv2.copyTo(cv2.GaussianBlur(white, (5, 1), processing.edge_sigma), cv2.compare(dx, dy, cv2.CMP_LT), along)
    shift = processing.edge_shift
    tone = cv2.max(cv2.min(along, cv2.add(white, shift)), cv2.subtract(white, shift))
    cv2.bitwise_and(eligible, cv2.compare(white, tone, cv2.CMP_NE), eligible)
    points = cv2.findNonZero(eligible)
    if points is None:
        return np.asarray(cv2.compare(white, limit, cv2.CMP_GT), dtype=np.uint8)

    # Adjacent proposals must see earlier accepted edits. Anchor the four
    # groups to the page grid so strip boundaries cannot affect the result.
    x, y = np.asarray(points, dtype=np.int32).reshape(-1, 2).T
    groups = 2 * (x & 1) + ((y + row_offset) & 1)
    positions = y * white.shape[1] + x
    pixels = white.flatten()
    proposal = np.asarray(tone, dtype=np.uint8).reshape(-1)
    for group in range(4):
        _preserve_strokes(pixels, proposal, positions[groups == group], white.shape[1])
    return np.asarray(cv2.compare(pixels.reshape(white.shape), limit, cv2.CMP_GT), dtype=np.uint8)


def _reduce_bitonal(samples: NDArray[np.uint8], size: tuple[int, int],
                    processing: _Processing = DEFAULT_PROCESSING, preview: PreviewProgress | None = None) -> Image.Image:
    """Reduce a borrowed MuPDF buffer to an independent 1-bit image."""
    if samples.shape == (size[1], size[0]):
        return Image.fromarray(samples > 127)
    white = cv2.resize(samples, size, interpolation=cv2.INTER_AREA)
    limit = (255 * (100 - processing.ink_coverage) + 50) // 100
    if not processing.smooth_edges or min(size) < 3:
        return Image.fromarray(white > limit)

    result = np.empty(white.shape, dtype=np.bool_)
    rows = max(1, _EDGE_STRIP_PIXELS // size[0])
    for top in range(0, size[1], rows):
        if preview:
            preview.update("Smoothing edges", top, size[1])
        bottom = min(top + rows, size[1])
        start = max(0, top - _EDGE_HALO)
        strip = _smooth_bitonal_edges(white[start:bottom + _EDGE_HALO], limit, start, processing)
        result[top:bottom] = strip[top - start:bottom - start]
    return Image.fromarray(result)


def _background(binary: Image.Image, processing: _Processing,
                optimize: bool) -> tuple[regions._Layer, jbig2.Candidate | None]:
    """Share the same lossless encoder selection across both processing modes."""
    encode = partial(encode_bitonal, codec=processing.binary_codec, flate_level=processing.flate_level)
    base = regions._Layer.binary(binary, (0, 0, *binary.size), encode)
    candidate = None
    if optimize and processing.try_jbig2 and processing.binary_codec is BitonalCodec.SMALLEST:
        candidate = jbig2.encode(binary, base.stream)
    return base, candidate


def _encode_scan(samples: NDArray[np.uint8], size: tuple[int, int], box: tuple[int, int, int, int] | None,
                 dpi: int, threshold: int, processing: _Processing, *, optimize_crops: bool,
                 preview: PreviewProgress | None = None) -> regions._Page:
    """Reduce, optionally trim and encode detached scan pixels in one worker."""
    if preview:
        preview.update("Resampling")
    binary = _reduce_bitonal(samples, size, processing, preview)
    if box is not None:
        with binary:
            binary = binary.crop(box)
    return _encode_page(binary, dpi, threshold, processing, optimize_crops=optimize_crops, preview=preview)


def _encode_page(
    rendered: Image.Image, dpi: int, threshold: int, processing: _Processing = DEFAULT_PROCESSING,
    overrides: tuple[regions._Region, ...] | None = None, *, optimize_crops: bool = True,
    preview: PreviewProgress | None = None,
) -> regions._Page:
    """Threshold a rendered image and encode its layers independently.

    Takes ownership of rendered and closes it even on failure. No PyMuPDF
    objects enter worker threads.
    """
    settings = processing.regions
    with rendered, ExitStack() as images:
        if preview:
            preview.update("Encoding image" if processing.recompress else "Analyzing image")
        if processing.recompress:
            base, candidate = _background(rendered, processing, optimize_crops)
            return regions._Page(base, dpi, (), (), candidate=candidate)
        encode_binary = partial(encode_bitonal, codec=processing.binary_codec, flate_level=processing.flate_level)
        boxes = overrides if overrides is not None else regions._resolve(rendered, settings)
        output_size = rendered.size
        gray = images.enter_context(rendered.convert("L"))
        for region in boxes:
            if region.color_text is regions._ColorTextMode.BINARY:
                box = regions._pixel_box(region.rect, rendered.size)
                with rendered.crop(box) as crop, _lettering(crop) as ink:
                    gray.paste(ink, box)
        binary = images.enter_context(_threshold_image(gray, threshold, processing, preview))
        layers: list[regions._Layer] = []
        results: list[regions._Layer | None] = []
        for region in boxes:
            if preview:
                preview.update("Processing regions")
            if region.color_text is regions._ColorTextMode.BINARY:
                results.append(None)
                continue
            target = regions._pixel_box(region.rect, output_size)
            with rendered.crop(regions._pixel_box(region.rect, rendered.size)) as crop:
                if region.shaded_mode and region.shaded_mode.binary:
                    with _clean_shaded(crop, binary, target, region) as cleaned:
                        # Inset text must paint above an enclosing illustration.
                        if not any(regions._intersection(layer.box, target) for layer in layers):
                            binary.paste(cleaned, target)
                            results.append(None)
                            continue
                        layer = regions._Layer.binary(cleaned, target, encode_binary)
                else:
                    with _enhance_crop(crop, region, 2) as prepared:
                        layer = regions._encode_crop(prepared, target, region, encode_binary,
                                                     optimize=optimize_crops)
                layers.append(layer)
                results.append(layer)
        if settings.denoise:
            if preview:
                preview.update("Removing specks")
            binary = images.enter_context(regions._denoise(binary, dpi, settings))
        for layer in layers:
            binary.paste(1, layer.box)
        if preview:
            preview.update("Encoding image")
        base, candidate = _background(binary, processing, optimize_crops)
        boxes = tuple(replace(region, output=_output(layer or base)) for region, layer in zip(boxes, results, strict=True))
        annotation = regions._annotation(rendered, boxes) if settings.preview_dir else None
        base_regions = tuple(i for i, layer in enumerate(results) if layer is None) if candidate else ()
        return regions._Page(base, dpi, tuple(layers), boxes, annotation, candidate, base_regions)
