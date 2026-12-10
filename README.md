# ComfyUI-HappyWan — Alibaba HappyWan (Wan 4.0) 45s Video, 70-Asset Reference & 1080P Edit Nodes

[简体中文说明](./README.zh-CN.md) · [HappyWan Prompting Guide](https://apimodels.app/happywan-guide) · [API Docs](https://apimodels.app/docs/happywan) · [No-Code Browser Studio](https://happywan4.video)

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

## Verified GA Per-Second Pricing (`$0.00` on Failed Tasks)

> **Limited-Time 10% Off Official Price (until `2026-12-14 00:00 UTC`):** Both `happywan` Standard (`$0.045 / $0.09 / $0.18 per s`) and `happywan-prime` Prime (`$0.07344 / $0.1512 / $0.3024 per s` out) automatically settle at **90% of the official GA rates below**!

| Tier (`model`) | 480P (10% Off -> Dec 14 / Regular GA) | 720P (10% Off -> Dec 14 / Regular GA) | 1080P (10% Off -> Dec 14 / Regular GA) | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **`happywan` (Standard)** | **$0.045 / s** ($0.05/s GA) | **$0.09 / s** ($0.10/s GA) | **$0.18 / s** ($0.20/s GA) | Input reference video billed at the same per-second rate |
| **`happywan-prime` (Prime)** | **$0.07344 / s** ($0.0816/s GA)<br>($0.0441/s promo · $0.049/s GA ref video) | **$0.1512 / s** ($0.168/s GA)<br>($0.09072/s promo · $0.1008/s GA ref video) | **$0.3024 / s** ($0.336/s GA)<br>($0.18144/s promo · $0.2016/s GA ref video) | High-throughput priority queue + 40% lower input reference video rate |

---

## Related Resources

- **Zero-Code Creator MCP Studio & Cloud Character/Voice Asset Kit**: [apimodels.app/mcp](https://apimodels.app/mcp)
- **Official HappyWan Usage & Prompting Guide**: [apimodels.app/happywan-guide](https://apimodels.app/happywan-guide)
- **184 Real HappyWan Prompts & Video Gallery**: [apimodels.app/happywan-prompts](https://apimodels.app/happywan-prompts)
- **HappyWan vs. Seedance 2.5 Benchmark**: [apimodels.app/happywan-vs-seedance-2-5](https://apimodels.app/happywan-vs-seedance-2-5)
- **Python & TypeScript SDK / CLI**: [github.com/apimodels/happywan-sdk](https://github.com/apimodels/happywan-sdk)
- **Claude Code & Cursor MCP Server**: [apimodels.app/docs/mcp](https://apimodels.app/docs/mcp)
- **Browser Video Studio (75 Welcome Credits)**: [happywan4.video](https://happywan4.video) · [中文工作台 happywan4.video/zh](https://happywan4.video/zh)
