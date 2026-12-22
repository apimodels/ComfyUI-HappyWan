# ComfyUI-HappyWan — Alibaba HappyWan (Wan 4.0) 45s Video, 70-Asset Reference & 1080P Edit Nodes

[简体中文说明](./README.zh-CN.md) · [HappyWan Prompting Guide](https://apimodels.app/happywan-guide) · [API Docs](https://apimodels.app/docs/happywan) · [No-Code Browser Studio](https://happywan4.video)

> **One pack for every model:** [ComfyUI-APIMODELS](https://github.com/apimodels/ComfyUI-APIMODELS) puts all APIMODELS image and video models, HappyWan included, behind one model dropdown. Install that one if you use more than one model; this pack stays for its HappyWan-specific nodes.

Zero-dependency **ComfyUI custom nodes** for Alibaba's **HappyWan** (**Wan 4.0** general availability: `happywan` Standard & `happywan-prime` Prime) — bringing **2–45 second single-pass native-audio video**, **Last-Frame-Only packshot reveals**, **70-asset multimodal `@`-binding**, and **1080P localized video editing** directly into any local or cloud ComfyUI canvas with **0 GB local VRAM overhead**.

> **Is HappyWan open-source (local `.safetensors` weights)?**
> Unlike Wan 2.1 / Wan 2.2, Alibaba's commercial **HappyWan (Wan 4.0)** model has **closed weights** and cannot run offline on a local 24 GB GPU. `ComfyUI-HappyWan` connects ComfyUI directly to the permanent GA `happywan` and `happywan-prime` endpoints on [APIMODELS (`apimodels.app`)](https://apimodels.app/models/happywan) (`$0.00` charged on failed tasks, no enterprise cloud KYB required). Prefer a zero-install browser UI with 75 welcome credits? Open [happywan4.video](https://happywan4.video) (or [happywan4.video/zh](https://happywan4.video/zh)).

---

## Included ComfyUI Nodes

| Node Name | Category | Capabilities |
| :--- | :--- | :--- |
| **`HappyWan 45s Text-to-Video (Wan 4.0)`** | `HappyWan (Wan 4.0)` | 2–45s single-pass MP4 generation with synchronized dialogue (`「 」`), SFX (`{ }`), and 7 ratios (`adaptive`, `21:9`, `16:9`, `4:3`, `1:1`, `3:4`, `9:16`). |
| **`HappyWan First / Last Frame Video (Wan 4.0)`** | `HappyWan (Wan 4.0)` | `first_frame` (Image-to-Video), `first_and_last_frame` interpolation, and **`last_frame_only`** (upload only the final product/logo frame and let HappyWan synthesize the motion resolving into it). |
| **`HappyWan 70-Asset Omni-Reference (Wan 4.0)`** | `HappyWan (Wan 4.0)` | Bind up to **50 reference images + 10 reference videos + 10 reference audio clips** (`@Image1`, `@Video1`, `@Audio1`) for multi-shot short-drama character and voice consistency. |
| **`HappyWan 1080P Video Edit & Extend (Wan 4.0)`** | `HappyWan (Wan 4.0)` | Automatically enforces official HappyWan `edit` invariants (`duration = -1`, `aspect_ratio = "adaptive"`) for up to **1080P** character/background/text replacement, plus video-only `extend`. |

Ready-to-drag JSON workflows live in [`./workflows/`](./workflows/).

---

## Installation (Zero Python Dependencies)

`ComfyUI-HappyWan` uses Python's standard library (`urllib.request`) only — **no `pip install` conflicts** with your existing PyTorch or ComfyUI environment:

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/apimodels/ComfyUI-HappyWan.git
# Restart ComfyUI
```

### Authentication (3 Options)

1. **Environment variable**: `export APIMODELS_API_KEY="sk_..."` before launching ComfyUI.
2. **One-click browser login** (shared with Claude Code & Cursor MCP): `npx -y apimodels-mcp login` (stores credentials in `~/.apimodels/credentials.json`, which `ComfyUI-HappyWan` reads automatically).
3. **Node widget**: paste your `sk_...` key from [apimodels.app/console/api-keys](https://apimodels.app/console/api-keys) into the `api_key` input on any node.

---

## Networks where the API is hard to reach, e.g. mainland China without a VPN (v1.0.1+)

Every request is retried, and when `api.apimodels.app` does not answer, the nodes switch by themselves to our backup addresses `apimodels.app` and `cn.apimodels.app`; result downloads do the same. A generation is never submitted, or charged, twice. Nothing to set up: update to v1.0.1.

## Verified GA Per-Second Pricing (`$0.00` on Failed Tasks)

| Tier (`model`) | 480P | 720P | 1080P | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **`happywan` (Standard)** | **$0.05 / s** | **$0.10 / s** | **$0.20 / s** | 58%–70% below Seedance 2.5; input reference video billed at the same per-second rate (`$0` for up to 50 ref images + 10 ref audios) |
| **`happywan-prime` (Prime)** | **$0.0816 / s** *($0.049/s ref video)* | **$0.168 / s** *($0.1008/s ref video)* | **$0.336 / s** *($0.2016/s ref video)* | High-throughput priority queue + 40% lower input reference video rate |

> Want Kling 4.5 (`$0.04165/s` promo), PixVerse V7 (60s 2K), Seedance 2.5, Nano Banana 3, and Wan 3.0 Spicy automatic moderation fallback in the same node pack? Install [`ComfyUI-APIMODELS`](https://github.com/apimodels/ComfyUI-APIMODELS).

---

## Related Resources

- **Zero-Code Creator MCP Studio & Cloud Character/Voice Asset Kit**: [apimodels.app/mcp](https://apimodels.app/mcp)
- **Official HappyWan Usage & Prompting Guide**: [apimodels.app/happywan-guide](https://apimodels.app/happywan-guide)
- **184 Real HappyWan Prompts & Video Gallery**: [apimodels.app/happywan-prompts](https://apimodels.app/happywan-prompts)
- **HappyWan vs. Seedance 2.5 Benchmark**: [apimodels.app/happywan-vs-seedance-2-5](https://apimodels.app/happywan-vs-seedance-2-5)
- **Python & TypeScript SDK / CLI**: [github.com/apimodels/happywan-sdk](https://github.com/apimodels/happywan-sdk)
- **Claude Code & Cursor MCP Server**: [apimodels.app/docs/mcp](https://apimodels.app/docs/mcp)
- **Browser Video Studio (75 Welcome Credits)**: [happywan4.video](https://happywan4.video) · [中文工作台 happywan4.video/zh](https://happywan4.video/zh)
