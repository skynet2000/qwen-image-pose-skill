"""Qwen-Image 3.0 Pro via Alibaba Cloud Model Studio's synchronous Images API."""
from __future__ import annotations

import base64
import io
import json
import os
import re
import tempfile
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from . import gallery_poses

MODEL = "qwen-image-3.0-pro"
TRANSFER = ("仅参考图1的身体姿势、四肢方向和拍摄角度。将图2中的人物调整为该姿势，"
            "保留图2的面部特征、发型、完整服装和背景。不要绘制参考人偶。")


def configuration():
    workspace = os.getenv("DASHSCOPE_WORKSPACE_ID", "").strip()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,62}", workspace):
        raise ValueError("Set DASHSCOPE_WORKSPACE_ID to your Beijing workspace ID (install/setup.md)")
    key = os.getenv("DASHSCOPE_API_KEY", "").strip()
    if not key or not key.isascii() or not key.isprintable():
        raise ValueError("Set DASHSCOPE_API_KEY for the same Beijing workspace")
    url = f"https://{workspace}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/images/generations"
    return url, key


def image_uri(path: Path) -> str:
    from PIL import Image

    if path.stat().st_size > 10 * 1024 * 1024:
        raise ValueError(f"Image exceeds 10 MB: {path}")
    raw = path.read_bytes()
    with Image.open(io.BytesIO(raw), formats=("JPEG", "PNG", "WEBP", "BMP", "GIF", "TIFF")) as img:
        mime = Image.MIME[img.format]
        if max(img.size) > min(8000, 10 * min(img.size)):
            raise ValueError(f"Image exceeds 8000 px or aspect ratio 10:1: {path}")
        img.verify()
    return f"data:{mime};base64," + base64.b64encode(raw).decode("ascii")


def request_png(url, key, body):
    from PIL import Image

    req = Request(url, data=json.dumps(body).encode(),
                  headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=300) as response:
            result = json.load(response)
    except HTTPError as exc:
        # Never echo provider error bodies, which may contain prompts or credentials.
        raise RuntimeError(f"Model Studio HTTP {exc.code}. Check workspace, key and request limits.") from None
    try:
        raw = base64.b64decode(result["data"][0]["b64_json"], validate=True)
    except (KeyError, IndexError, TypeError, ValueError):
        raise ValueError("Expected data[0].b64_json in Model Studio response") from None
    with Image.open(io.BytesIO(raw), formats=("PNG",)) as img:
        img.verify()
    return raw


def generate(args):
    out = Path(args.out)
    if out.suffix.lower() != ".png" or out.is_dir():
        raise ValueError("--out must be a PNG file path")
    if not args.prompt.strip():
        raise ValueError("Empty prompt")
    if not 0 <= args.seed <= 2147483647:
        raise ValueError("Seed must be between 0 and 2147483647")
    if args.size != "auto":
        if not re.fullmatch(r"[1-9][0-9]{0,3}x[1-9][0-9]{0,3}", args.size):
            raise ValueError("Use --size auto or WIDTHxHEIGHT")
        w, h = map(int, args.size.split("x"))
        if not 512**2 <= w * h <= 2048**2 or max(w, h) > 8 * min(w, h):
            raise ValueError("Size must be 512²–2048² pixels with aspect ratio at most 8:1")

    body = dict(model=MODEL, prompt=args.prompt, seed=args.seed, size=args.size,
                n=1, response_format="b64_json")
    if args.negative:
        body["negative_prompt"] = args.negative
    if not args.dry_run:
        url, key = configuration()
    paths = []
    if args.gen_cmd == "edit":
        paths = args.input
        if len(paths) > 3:
            raise ValueError("Qwen-Image 3.0 Pro accepts at most three images")
    elif args.gen_cmd == "transfer":
        paths = [args.char]
        if args.gallery_pose is not None:
            if args.dry_run:
                if not any(i["id"] == args.gallery_pose for i in gallery_poses._load_catalog()):
                    raise ValueError("Unknown gallery pose")
            else:
                paths.insert(0, gallery_poses.resolve_pose(args.gallery_pose))
        else:
            paths.insert(0, args.pose_ref)
    if any(path.resolve() == out.resolve() for path in paths):
        raise ValueError("--out must differ from the input images")
    if paths:
        body["image"] = [image_uri(path) for path in paths]
    summary = dict(model=MODEL, out=str(out), size=args.size, seed=args.seed,
                   images=2 if args.gen_cmd == "transfer" else len(paths), dry_run=args.dry_run)
    if args.dry_run:
        return summary

    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as folder:
        path = Path(folder) / "result.png"
        path.write_bytes(request_png(url, key, body))
        path.replace(out)
    return summary
