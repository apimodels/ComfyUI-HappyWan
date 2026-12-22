# ComfyUI-HappyWan — 阿里 HappyWan（Wan 4.0）45 秒有声视频、70 参考锁脸与 1080P 局部编辑节点

[English README](./README.md) · [HappyWan 官方提示词完整指南](https://apimodels.app/zh/happywan-guide) · [API 接口文档](https://apimodels.app/zh/docs/happywan) · [免 Key 中文在线工作台](https://happywan4.video/zh)

> **想一个包用上全部模型？** 安装 [ComfyUI-APIMODELS](https://github.com/apimodels/ComfyUI-APIMODELS)：APIMODELS 的全部图片和视频模型（包括 HappyWan）都在一个下拉框里。本包继续保留，提供 HappyWan 的专用节点。

零第三方依赖的 **ComfyUI 自定义节点包**，用于在本地或云端 ComfyUI 画布中直接调用阿里正式版 **HappyWan（Wan 4.0：`happywan` 标准档与 `happywan-prime` 高速档）**，支持 **单次 2–45 秒原生有声视频直出**、**单尾帧商品落版**、**最多 70 个多模态参考素材 `@` 绑定** 以及 **最高 1080P 局部视频编辑与续写**（本地显卡 0 显存占用）。

> **HappyWan 开源本地权重了吗？**
> 与开源的 Wan 2.1 / 2.2 不同，阿里商业旗舰 **HappyWan（Wan 4.0）** 目前未开源 `.safetensors` 权重，无法离线跑在本地显卡上。`ComfyUI-HappyWan` 通过面向创作者与开发者的多模态创作工作台 [APIMODELS (`apimodels.app`)](https://apimodels.app/zh/models/happywan) 直连永久正式版模型（免企业实名认证，失败任务 `$0.00` 不扣费；**至 2026-12-14 00:00 UTC 享限时官方 9 折：标准档 `$0.045 / $0.09 / $0.18 每秒`，Prime 高速档同步 9 折**）。如果你不想装 ComfyUI，也可直接打开 [apimodels.app 7 模式全功能网页工作台](https://apimodels.app/zh/models/happywan)、[MCP 创作室 `/zh/mcp`（含云端角色与音色资产库）](https://apimodels.app/zh/mcp) 或 [happywan4.video/zh](https://happywan4.video/zh)。

---

## 包含的 4 个核心节点

1. **`HappyWan 45s Text-to-Video (Wan 4.0)`**：单次直出 2–45 秒带同步对白（`「 」`）、拟音（`{ }`）、呼吸气口（`「<叹气>」`）及 7 大中文方言的 MP4 视频，支持 `21:9` 宽银幕与 `adaptive` 等 7 种画幅。
2. **`HappyWan First / Last Frame Video (Wan 4.0)`**：覆盖首帧图生、首尾帧平滑运镜，以及 HappyWan 独有的 **单尾帧模式（`last_frame_only`）**。
3. **`HappyWan 70-Asset Omni-Reference (Wan 4.0)`**：单次最多绑定 **50 张设定图 + 10 段参考视频 + 10 段参考音频**，解决短剧多角色同框锁脸与固定音色问题。
4. **`HappyWan 1080P Video Edit & Extend (Wan 4.0)`**：在 `edit` 局部编辑模式下自动锁定官方强制参数 `duration = -1` 与 `aspect_ratio = "adaptive"`，支持最高 **1080P** 视频换主角、换背景与改画面文字；在 `extend` 模式下自动校验纯视频续写约束。

可直接拖入 ComfyUI 的工作流模板位于 [`./workflows/`](./workflows/)。

---

## 一键安装（零 Python 依赖冲突）

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/apimodels/ComfyUI-HappyWan.git
# 重启 ComfyUI 即可在右键菜单 HappyWan (Wan 4.0) 下找到全部 4 个节点
```

密钥配置支持三种方式：设置环境变量 `APIMODELS_API_KEY`、运行 `npx -y apimodels-mcp login` 浏览器一键授权（自动读取 `~/.apimodels/credentials.json`），或直接粘贴在节点的 `api_key` 输入框内。

## 网络说明：国内不开代理也能用（v1.0.1 起）

每个请求都会自动重试；主线路 `api.apimodels.app` 没有回应时，节点会自己改走备用线路 `apimodels.app` 和 `cn.apimodels.app`，下载结果文件也一样。同一个任务不会被重复提交，也不会重复扣费。不需要任何设置，升级到 v1.0.1 即可。
