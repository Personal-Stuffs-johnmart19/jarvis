from local_mode.model import generate_content
# actions/vision_click.py
# Jarvis — click anywhere on screen by describing it (vision → coordinates)

import io
import re
import sys
from pathlib import Path

try:
    import mss
    _MSS = True
except ImportError:
    _MSS = False

try:
    from PIL import Image
    _PIL = True
except ImportError:
    _PIL = False

MODEL = "gemini-3.6-flash"


def get_base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent.parent


CONFIG_PATH = get_base_dir() / "config" / "local_mode.api_keys.json"


def _get_api_key() -> str:
    from local_mode.api_keys import next_key
    return next_key()


def _screenshot_jpeg() -> tuple[bytes, float, float, int, int]:
    if not _MSS:
        raise RuntimeError("mss is not installed.")
    with mss.mss() as sct:
        mon       = sct.monitors[1]
        shot      = sct.grab(mon)
        png_bytes = mss.tools.to_png(shot.rgb, shot.size)
        orig_w, orig_h = shot.size
        left, top = int(mon.get("left", 0)), int(mon.get("top", 0))
    if _PIL:
        img = Image.open(io.BytesIO(png_bytes)).convert("RGB")
        img.thumbnail([1280, 1280], Image.BILINEAR)
        thumb_w, thumb_h = img.size
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=88)
        scale_x = orig_w / thumb_w if thumb_w else 1.0
        scale_y = orig_h / thumb_h if thumb_h else 1.0
        return buf.getvalue(), scale_x, scale_y, left, top
    return png_bytes, 1.0, 1.0, left, top


def _find_coordinates(image_bytes: bytes, target: str) -> tuple[int, int] | None:
    from google.genai import types as gtypes

    prompt = (
        "You are Jarvis's screen-click module. Find the UI element described "
        "by the user in this screenshot. Return ONLY JSON with the pixel "
        "coordinates of the element's CENTER, in the screenshot's own pixel "
        f"dimensions.\n\nUser wants to click on: \"{target}\"\n\n"
        "Reply with exactly: {\"x\": <int>, \"y\": <int>}"
    )
    try:
        resp = generate_content(
            model=MODEL,
            contents=[
                gtypes.Part.from_bytes(data=image_bytes, mime_type="image/jpeg"),
                prompt,
            ],
        )
    except Exception as e:
        raise RuntimeError(f"Vision call failed: {e}")

    text = (resp.text or "").strip()
    match = re.search(r"\{\s*\"x\"\s*:\s*(-?\d+)\s*,\s*\"y\"\s*:\s*(-?\d+)\s*\}",
                      text, re.IGNORECASE)
    if not match:
        raise RuntimeError(f"Could not locate the element: '{target}'.")
    return int(match.group(1)), int(match.group(2))


def vision_click_action(
    parameters: dict,
    response=None,
    player=None,
    session_memory=None,
) -> str:
    """Click a UI element on screen by describing it."""
    params = parameters or {}
    target = str(params.get("target", params.get("what", ""))).strip()
    double = str(params.get("click", "")).lower() in ("double", "2", "twice")
    just_report = str(params.get("only_coords", "")).lower() in ("true", "1", "yes")

    if not target:
        return ("Tell me what to click on the screen, sir — e.g. 'the Send "
                "button', 'the search box'.")

    try:
        img, scale_x, scale_y, left, top = _screenshot_jpeg()
        raw_x, raw_y = _find_coordinates(img, target)
        x = left + round(raw_x * scale_x)
        y = top + round(raw_y * scale_y)
    except Exception as e:
        return f"Vision click failed: {e}"

    if just_report:
        return f"Found '{target}' at screen coordinates ({x}, {y}), sir."

    try:
        import pyautogui
        if double:
            pyautogui.doubleClick(x, y)
            return f"Double-clicked '{target}' at ({x}, {y}), sir."
        pyautogui.click(x, y)
        return f"Clicked '{target}' at ({x}, {y}), sir."
    except Exception as e:
        return f"Found '{target}' at ({x}, {y}) but the click failed: {e}"
