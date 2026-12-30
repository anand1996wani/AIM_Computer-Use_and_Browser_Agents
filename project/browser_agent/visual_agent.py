"""Module 3: Computer-Use UIs — screenshot-action loop, coordinate grounding, and visual verification.

Grounds coordinates on the HTML5 <canvas> legacy approval seal widget strictly from
rendered pixels (no DOM buttons exist inside the canvas) using Pillow color segmentation.
The same `ground_button_center(png_bytes)` interface can be swapped with a vision LLM later.
"""
import argparse
from io import BytesIO
import json
from pathlib import Path
import sys

from PIL import Image, ImageDraw

# Target button colors painted by portal/server.py on #legacy-seal-canvas
GREEN_PENDING = (22, 163, 74)   # #16a34a
BLUE_SEALED = (37, 99, 235)     # #2563eb


def _find_color_bbox(image, target_rgb, tolerance=30):
    rgb = image.convert("RGB")
    pixels = rgb.load()
    width, height = rgb.size
    tr, tg, tb = target_rgb
    min_x, min_y = width, height
    max_x, max_y = -1, -1
    count = 0
    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            if abs(r - tr) <= tolerance and abs(g - tg) <= tolerance and abs(b - tb) <= tolerance:
                count += 1
                if x < min_x:
                    min_x = x
                if y < min_y:
                    min_y = y
                if x > max_x:
                    max_x = x
                if y > max_y:
                    max_y = y
    if count < 200 or max_x < min_x:
        return None
    return (min_x, min_y, max_x, max_y, count)


def ground_button_center(png_bytes, target_rgb=GREEN_PENDING):
    """Return grounded bounding box and center coordinates from a screenshot."""
    image = Image.open(BytesIO(png_bytes))
    bbox = _find_color_bbox(image, target_rgb)
    if bbox is None:
        return None
    min_x, min_y, max_x, max_y, pixel_count = bbox
    return {
        "bbox": [min_x, min_y, max_x, max_y],
        "center": [(min_x + max_x) // 2, (min_y + max_y) // 2],
        "pixel_count": pixel_count,
    }


def annotate_grounding(png_bytes, center, out_path, bbox=None):
    image = Image.open(BytesIO(png_bytes)).convert("RGB")
    draw = ImageDraw.Draw(image)
    if bbox:
        draw.rectangle(bbox, outline=(239, 68, 68), width=2)
    cx, cy = center
    draw.line((cx - 14, cy, cx + 14, cy), fill=(239, 68, 68), width=2)
    draw.line((cx, cy - 14, cx, cy + 14), fill=(239, 68, 68), width=2)
    draw.ellipse((cx - 6, cy - 6, cx + 6, cy + 6), outline=(239, 68, 68), width=2)
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(out_path, format="PNG")


def run_visual_seal_step(page, screenshot_dir=None):
    """Screenshot -> ground button coordinates -> click -> visually verify SEALED state."""
    canvas = page.get_by_label("Legacy seal canvas")
    canvas.wait_for()
    box = canvas.bounding_box()
    if not box:
        raise RuntimeError("Canvas bounding box unavailable")

    before_png = canvas.screenshot()
    grounded = ground_button_center(before_png, target_rgb=GREEN_PENDING)
    if not grounded:
        return {"ok": False, "reason": "pending_seal_button_not_found"}

    cx, cy = grounded["center"]
    if screenshot_dir:
        annotate_grounding(
            before_png,
            (cx, cy),
            Path(screenshot_dir) / "canvas-before-grounded.png",
            bbox=grounded["bbox"],
        )

    # Convert canvas-local coordinates to viewport coordinates and click
    page.mouse.click(box["x"] + cx, box["y"] + cy)
    page.wait_for_function("document.getElementById('seal-status').textContent.trim() === 'SEALED'")

    after_png = canvas.screenshot()
    verified = ground_button_center(after_png, target_rgb=BLUE_SEALED) is not None
    if screenshot_dir:
        Path(screenshot_dir).mkdir(parents=True, exist_ok=True)
        (Path(screenshot_dir) / "canvas-after-sealed.png").write_bytes(after_png)

    return {
        "ok": verified,
        "grounded_bbox": grounded["bbox"],
        "clicked_canvas_xy": [cx, cy],
        "visual_state_verified": "SEALED" if verified else "UNVERIFIED",
    }


def demo(offset_seal=False, screenshot_dir=None, headless=True):
    from playwright.sync_api import sync_playwright
    from portal.server import DEMO_PASS, DEMO_USER, run_portal

    with run_portal() as (url, _state):
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=headless)
            context = browser.new_context(viewport={"width": 1100, "height": 800})
            page = context.new_page()
            page.goto(f"{url}/login", wait_until="domcontentloaded")
            page.get_by_label("Username").fill(DEMO_USER)
            page.get_by_label("Password").fill(DEMO_PASS)
            page.get_by_role("button", name="Sign in").click()
            page.get_by_role("table", name="Procurement Requests").wait_for()
            suffix = "?offset_seal=1" if offset_seal else ""
            page.goto(f"{url}/requests/PR-1003{suffix}", wait_until="domcontentloaded")
            result = run_visual_seal_step(page, screenshot_dir=screenshot_dir)
            context.close()
            browser.close()
    return result


def main():
    parser = argparse.ArgumentParser(description="Module 3: Visual agent coordinate grounding on HTML5 canvas widget.")
    parser.add_argument("--offset-seal", action="store_true", help="Shift canvas button to prove grounding beats fixed coords.")
    parser.add_argument("--screenshots", type=Path, help="Directory to save grounded and verified PNG screenshots.")
    args = parser.parse_args()
    result = demo(offset_seal=args.offset_seal, screenshot_dir=args.screenshots)
    print(json.dumps(result, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
