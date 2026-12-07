"""
ComfyUI-HappyWan — Zero-dependency ComfyUI custom nodes for Alibaba HappyWan (Wan 4.0 GA).

Supports:
  1. HappyWanTextToVideo       (2-45s single-pass native audio video, 7 ratios incl. 21:9)
  2. HappyWanFirstLastFrame    (First Frame, First + Last Frame, and Last-Frame-Only)
  3. HappyWanOmniReference70   (Up to 70 multimodal assets: 50 images + 10 videos + 10 audios)
  4. HappyWanVideoEdit1080P    (1080P localized video editing & video-only extension)

Powered by APIMODELS (https://apimodels.app/models/happywan) | No-code browser studio: https://happywan4.video
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

DEFAULT_ENDPOINT = "https://api.apimodels.app/v1/video/generations"
MODELS = ["happywan", "happywan-prime"]
RESOLUTIONS = ["480p", "720p", "1080p"]
ASPECT_RATIOS = ["adaptive", "21:9", "16:9", "4:3", "1:1", "3:4", "9:16"]


def _resolve_api_key(api_key: str) -> str:
    key = (api_key or "").strip() or os.environ.get("APIMODELS_API_KEY", "").strip()
    if not key:
        cred_path = Path.home() / ".apimodels" / "credentials.json"
        if cred_path.is_file():
            try:
                data = json.loads(cred_path.read_text(encoding="utf-8"))
                key = str(data.get("apiKey") or data.get("api_key") or "").strip()
            except Exception:
                pass
    if not key:
        raise ValueError(
            "Missing APIMODELS API key. Paste your sk_... key into the node's api_key field, "
            "export APIMODELS_API_KEY, or get one at https://apimodels.app/console/api-keys"
        )
    return key


def _split_urls(raw: str, max_items: int, field_name: str) -> List[str]:
    urls = [line.strip() for line in (raw or "").replace(",", "\n").splitlines() if line.strip()]
    if len(urls) > max_items:
        raise ValueError(f"{field_name} accepts at most {max_items} URLs (received {len(urls)})")
    for u in urls:
        if not (u.startswith("https://") or u.startswith("http://") or u.startswith("asset://")):
            raise ValueError(f"{field_name} item must be an http(s):// or asset:// URL: {u}")
    return urls


def validate_happywan_request(body: Dict[str, Any]) -> Dict[str, Any]:
    for banned in ("seed", "prompt_extend"):
        if banned in body:
            raise ValueError(f"HappyWan rejects '{banned}' with HTTP 400; remove it from payload.")
    prompt = str(body.get("prompt") or "").strip()
    if not prompt:
        raise ValueError("prompt cannot be empty.")
    if len(prompt) > 25000:
        raise ValueError(f"prompt length ({len(prompt)}) exceeds HappyWan 25,000-character limit.")
    ratio = body.get("aspect_ratio", "adaptive")
    if ratio not in ASPECT_RATIOS:
        raise ValueError(f"aspect_ratio '{ratio}' invalid; must be one of {ASPECT_RATIOS}.")
    dur = body.get("duration", 5)
    if dur != -1 and not (isinstance(dur, int) and 2 <= dur <= 45):
        raise ValueError("duration must be an integer from 2 to 45, or -1 (automatic).")
    task_type = body.get("reference_task_type")
    if task_type == "extend":
        if body.get("reference_image_urls") or body.get("reference_audio_urls"):
            raise ValueError("extend mode accepts reference_video_urls (1-10 clips) ONLY.")
        if not body.get("reference_video_urls"):
            raise ValueError("extend mode requires at least 1 URL in reference_video_urls.")
    return body


def _output_dir() -> Path:
    try:
        import folder_paths  # type: ignore
        return Path(folder_paths.get_output_directory())
    except Exception:
        out = Path(tempfile.gettempdir()) / "comfyui_happywan_outputs"
        out.mkdir(parents=True, exist_ok=True)
        return out


def _submit_and_poll(
    body: Dict[str, Any],
    api_key: str,
    endpoint: str = DEFAULT_ENDPOINT,
    poll_interval_sec: int = 5,
    timeout_sec: int = 900,
    download_mp4: bool = True,
) -> Tuple[str, str, str, str]:
    validate_happywan_request(body)
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "ComfyUI-HappyWan/1.0.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            created = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HappyWan submit HTTP {exc.code}: {detail}") from exc

    data = created.get("data") or created
    task_id = str(data.get("taskId") or data.get("task_id") or "")
    if not task_id:
        raise RuntimeError(f"Unexpected response without taskId: {created}")

    deadline = time.time() + timeout_sec
    video_url = ""
    last_frame_url = ""
    while time.time() < deadline:
        time.sleep(poll_interval_sec)
        poll_req = urllib.request.Request(
            f"{endpoint}?task_id={task_id}",
            headers={"Authorization": f"Bearer {api_key}", "User-Agent": "ComfyUI-HappyWan/1.0.0"},
        )
        with urllib.request.urlopen(poll_req, timeout=30) as resp:
            polled = json.loads(resp.read().decode("utf-8"))
        pdata = polled.get("data") or polled
        state = str(pdata.get("state") or pdata.get("status") or "").lower()
        if state in ("completed", "succeeded"):
            urls = pdata.get("resultUrls") or pdata.get("result_urls") or []
            video_url = str(urls[0] if urls else pdata.get("video_url") or "")
            last_frame_url = str(pdata.get("lastFrameUrl") or pdata.get("last_frame_url") or "")
            break
        if state in ("failed", "canceled", "error"):
            raise RuntimeError(f"HappyWan task {task_id} failed ($0.00 billed): {pdata}")
    else:
        raise TimeoutError(f"HappyWan task {task_id} still running after {timeout_sec}s; poll ?task_id={task_id}")

    local_path = ""
    if download_mp4 and video_url:
        target = _output_dir() / f"happywan_{task_id}.mp4"
        urllib.request.urlretrieve(video_url, str(target))
        local_path = str(target)

    return (video_url, local_path, last_frame_url, task_id)


class HappyWanTextToVideo:
    CATEGORY = "HappyWan (Wan 4.0)"
    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("video_url", "local_mp4_path", "last_frame_url", "task_id")
    FUNCTION = "generate"

    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Any]:
        return {
            "required": {
                "prompt": ("STRING", {
                    "multiline": True,
                    "default": "21:9 cinema tracking shot. Shot 1 (0-7s): Rain-wet neon alley in Tokyo, a detective folds an umbrella, {raindrops hitting canvas}. Shot 2 (7-15s): Warm cafe door opens, {brass bell chime}, she says 「Glad you waited.」",
                }),
                "model": (MODELS, {"default": "happywan"}),
                "duration": ("INT", {"default": 15, "min": 2, "max": 45, "step": 1}),
                "resolution": (RESOLUTIONS, {"default": "720p"}),
                "aspect_ratio": (ASPECT_RATIOS, {"default": "21:9"}),
                "generate_audio": ("BOOLEAN", {"default": True}),
            },
            "optional": {
                "api_key": ("STRING", {"default": ""}),
                "download_mp4": ("BOOLEAN", {"default": True}),
            },
        }

    def generate(
        self,
        prompt: str,
        model: str,
        duration: int,
        resolution: str,
        aspect_ratio: str,
        generate_audio: bool,
        api_key: str = "",
        download_mp4: bool = True,
    ) -> Tuple[str, str, str, str]:
        key = _resolve_api_key(api_key)
        body = {
            "model": model,
            "prompt": prompt,
            "duration": int(duration),
            "resolution": resolution,
            "aspect_ratio": aspect_ratio,
            "generate_audio": bool(generate_audio),
        }
        return _submit_and_poll(body, key, download_mp4=download_mp4)


class HappyWanFirstLastFrame:
    CATEGORY = "HappyWan (Wan 4.0)"
    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("video_url", "local_mp4_path", "last_frame_url", "task_id")
    FUNCTION = "generate"

    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Any]:
        return {
            "required": {
                "prompt": ("STRING", {"multiline": True, "default": "Smooth crane transition resolving cleanly onto the hero frame, natural motion blur and ambient sound."}),
                "frame_mode": (["first_frame", "first_and_last_frame", "last_frame_only"], {"default": "first_frame"}),
                "model": (MODELS, {"default": "happywan"}),
                "duration": ("INT", {"default": 10, "min": 2, "max": 45, "step": 1}),
                "resolution": (RESOLUTIONS, {"default": "720p"}),
                "aspect_ratio": (ASPECT_RATIOS, {"default": "adaptive"}),
                "generate_audio": ("BOOLEAN", {"default": True}),
            },
            "optional": {
                "first_frame_url": ("STRING", {"default": ""}),
                "last_frame_url": ("STRING", {"default": ""}),
                "api_key": ("STRING", {"default": ""}),
                "download_mp4": ("BOOLEAN", {"default": True}),
            },
        }

    def generate(
        self,
        prompt: str,
        frame_mode: str,
        model: str,
        duration: int,
        resolution: str,
        aspect_ratio: str,
        generate_audio: bool,
        first_frame_url: str = "",
        last_frame_url: str = "",
        api_key: str = "",
        download_mp4: bool = True,
    ) -> Tuple[str, str, str, str]:
        key = _resolve_api_key(api_key)
        first = first_frame_url.strip()
        last = last_frame_url.strip()
        if frame_mode in ("first_frame", "first_and_last_frame") and not first:
            raise ValueError(f"{frame_mode} requires first_frame_url.")
        if frame_mode in ("last_frame_only", "first_and_last_frame") and not last:
            raise ValueError(f"{frame_mode} requires last_frame_url.")

        body: Dict[str, Any] = {
            "model": model,
            "prompt": prompt,
            "duration": int(duration),
            "resolution": resolution,
            "aspect_ratio": aspect_ratio,
            "generate_audio": bool(generate_audio),
        }
        if frame_mode != "last_frame_only" and first:
            body["first_frame_url"] = first
        if frame_mode != "first_frame" and last:
            body["last_frame_url"] = last
        return _submit_and_poll(body, key, download_mp4=download_mp4)


class HappyWanOmniReference70:
    CATEGORY = "HappyWan (Wan 4.0)"
    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("video_url", "local_mp4_path", "last_frame_url", "task_id")
    FUNCTION = "generate"

    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Any]:
        return {
            "required": {
                "prompt": ("STRING", {
                    "multiline": True,
                    "default": "Asset Manifest: @Image1 is the lead character; @Image2 is the street cafe environment; @Audio1 is the character's voice timbre. Medium tracking shot as @Image1 walks onto the terrace and says 「Everything is ready.」",
                }),
                "model": (MODELS, {"default": "happywan"}),
                "duration": ("INT", {"default": 15, "min": -1, "max": 45, "step": 1}),
                "resolution": (RESOLUTIONS, {"default": "720p"}),
                "aspect_ratio": (ASPECT_RATIOS, {"default": "16:9"}),
                "generate_audio": ("BOOLEAN", {"default": True}),
            },
            "optional": {
                "reference_image_urls": ("STRING", {"multiline": True, "default": ""}),
                "reference_video_urls": ("STRING", {"multiline": True, "default": ""}),
                "reference_audio_urls": ("STRING", {"multiline": True, "default": ""}),
                "api_key": ("STRING", {"default": ""}),
                "download_mp4": ("BOOLEAN", {"default": True}),
            },
        }

    def generate(
        self,
        prompt: str,
        model: str,
        duration: int,
        resolution: str,
        aspect_ratio: str,
        generate_audio: bool,
        reference_image_urls: str = "",
        reference_video_urls: str = "",
        reference_audio_urls: str = "",
        api_key: str = "",
        download_mp4: bool = True,
    ) -> Tuple[str, str, str, str]:
        key = _resolve_api_key(api_key)
        imgs = _split_urls(reference_image_urls, 50, "reference_image_urls")
        vids = _split_urls(reference_video_urls, 10, "reference_video_urls")
        auds = _split_urls(reference_audio_urls, 10, "reference_audio_urls")
        if not (imgs or vids or auds):
            raise ValueError("Provide at least one URL in reference_image_urls, reference_video_urls, or reference_audio_urls.")
        dur = -1 if int(duration) <= 0 else max(2, int(duration))
        body: Dict[str, Any] = {
            "model": model,
            "prompt": prompt,
            "duration": dur,
            "resolution": resolution,
            "aspect_ratio": aspect_ratio,
            "generate_audio": bool(generate_audio),
            "reference_task_type": "reference",
        }
        if imgs:
            body["reference_image_urls"] = imgs
        if vids:
            body["reference_video_urls"] = vids
        if auds:
            body["reference_audio_urls"] = auds
        return _submit_and_poll(body, key, download_mp4=download_mp4)


class HappyWanVideoEdit1080P:
    CATEGORY = "HappyWan (Wan 4.0)"
    RETURN_TYPES = ("STRING", "STRING", "STRING", "STRING")
    RETURN_NAMES = ("video_url", "local_mp4_path", "last_frame_url", "task_id")
    FUNCTION = "generate"

    @classmethod
    def INPUT_TYPES(cls) -> Dict[str, Any]:
        return {
            "required": {
                "task_mode": (["edit", "extend"], {"default": "edit"}),
                "source_video_urls": ("STRING", {"multiline": True, "default": "https://example.com/source.mp4"}),
                "prompt": ("STRING", {
                    "multiline": True,
                    "default": "Based on @Video1, replace the main character with @Image1 while keeping original camera motion, pacing, and ambient sound intact.",
                }),
                "model": (MODELS, {"default": "happywan-prime"}),
                "resolution": (RESOLUTIONS, {"default": "1080p"}),
                "extend_duration": ("INT", {"default": 15, "min": 2, "max": 45, "step": 1}),
            },
            "optional": {
                "reference_image_urls": ("STRING", {"multiline": True, "default": ""}),
                "api_key": ("STRING", {"default": ""}),
                "download_mp4": ("BOOLEAN", {"default": True}),
            },
        }

    def generate(
        self,
        task_mode: str,
        source_video_urls: str,
        prompt: str,
        model: str,
        resolution: str,
        extend_duration: int = 15,
        reference_image_urls: str = "",
        api_key: str = "",
        download_mp4: bool = True,
    ) -> Tuple[str, str, str, str]:
        key = _resolve_api_key(api_key)
        vids = _split_urls(source_video_urls, 10, "source_video_urls")
        if not vids:
            raise ValueError("source_video_urls requires 1-10 video URLs.")
        imgs = _split_urls(reference_image_urls, 50, "reference_image_urls")
        if task_mode == "extend" and imgs:
            raise ValueError("HappyWan extend mode accepts source_video_urls ONLY (no reference_image_urls).")

        # Official HappyWan Video Edit invariant: lock duration=-1 and aspect_ratio='adaptive'
        body: Dict[str, Any] = {
            "model": model,
            "prompt": prompt,
            "duration": -1 if task_mode == "edit" else int(extend_duration),
            "resolution": resolution,
            "aspect_ratio": "adaptive",
            "generate_audio": True,
            "reference_task_type": task_mode,
            "reference_video_urls": vids,
        }
        if imgs:
            body["reference_image_urls"] = imgs
        return _submit_and_poll(body, key, download_mp4=download_mp4)


NODE_CLASS_MAPPINGS = {
    "HappyWanTextToVideo": HappyWanTextToVideo,
    "HappyWanFirstLastFrame": HappyWanFirstLastFrame,
    "HappyWanOmniReference70": HappyWanOmniReference70,
    "HappyWanVideoEdit1080P": HappyWanVideoEdit1080P,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "HappyWanTextToVideo": "HappyWan 45s Text-to-Video (Wan 4.0)",
    "HappyWanFirstLastFrame": "HappyWan First / Last Frame Video (Wan 4.0)",
    "HappyWanOmniReference70": "HappyWan 70-Asset Omni-Reference (Wan 4.0)",
    "HappyWanVideoEdit1080P": "HappyWan 1080P Video Edit & Extend (Wan 4.0)",
}


def _self_test() -> None:
    assert set(NODE_CLASS_MAPPINGS) == set(NODE_DISPLAY_NAME_MAPPINGS)
    for cls in NODE_CLASS_MAPPINGS.values():
        spec = cls.INPUT_TYPES()
        assert "required" in spec
    validate_happywan_request({
        "model": "happywan",
        "prompt": "Shot 1 (0-10s): Test clip",
        "duration": 10,
        "resolution": "720p",
        "aspect_ratio": "21:9",
    })
    validate_happywan_request({
        "model": "happywan-prime",
        "prompt": "Edit @Video1 with @Image1",
        "duration": -1,
        "resolution": "1080p",
        "aspect_ratio": "adaptive",
        "reference_task_type": "edit",
        "reference_video_urls": ["https://example.com/a.mp4"],
    })
    for bad in (
        {"prompt": "x", "seed": 42},
        {"prompt": "x", "prompt_extend": True},
        {"prompt": "x", "aspect_ratio": "auto"},
        {"prompt": "x", "reference_task_type": "extend", "reference_video_urls": ["https://a.mp4"], "reference_image_urls": ["https://b.png"]},
    ):
        try:
            validate_happywan_request(bad)
            raise AssertionError(f"Expected validation error for {bad}")
        except ValueError:
            pass
    print("ComfyUI-HappyWan self-test: 8/8 checks passed")


if __name__ == "__main__":
    if "--self-test" in sys.argv:
        _self_test()
