# ComfyUI-Upscale-Presets

一个很小的 ComfyUI 自定义节点：把「放大尺寸档位」和「Logo / 普通图模式」做成下拉和开关，
并输出放大工作流要用的 `megapixels`、提示词、文件名前缀，以及一组**保持原图比例**的最终尺寸。

为 **Qwen-Image 2.1 (Turbo)** 这类按"像素预算"生成的工作流写的，也可以接到任何
用 `ImageScaleToTotalPixels` 的放大流程里。

## 安装

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/refrain112888/ComfyUI-Upscale-Presets
```

没有额外依赖，重启 ComfyUI 即可（ComfyUI Manager 里改完节点列表后刷新一次）。

## 节点

**Qwen 放大预设 (1K/1.5K/2K · Logo)**，类名 `QwenUpscalePreset`，分类 `Qwen`。

### 输入

| 输入 | 说明 |
|---|---|
| `image` | 原图。只用来读长宽比，按它算 `final_width` / `final_height`。 |
| `size` | `1K` / `1.5K` / `2K` → 输出 `megapixels` = 1.0 / 2.25 / 4.0。ComfyUI 里 1 MP = 1024×1024 像素，所以方形正好是 1024² / 1536² / 2048²，非方形按比例。 |
| `logo` | 开 = Logo/图标提示词（矢量感、纯平涂、不加元素）；关 = 普通图片放大提示词（保构图/光影/文字，只提清晰度）。 |
| `prompt_logo` | Logo/图标模式的提示词，可自行修改。 |
| `prompt_normal` | 普通图片模式的提示词，可自行修改。 |

两个提示词里的 `{size}` 会被替换成当前档位（`1K` / `1.5K` / `2K`）。

### 输出

| 输出 | 接法 |
|---|---|
| `megapixels` (FLOAT) | → `ImageScaleToTotalPixels.megapixels` |
| `prompt` (STRING) | → `TextEncodeQwenImage21.prompt`（或任何吃提示词的节点） |
| `prefix` (STRING) | → `SaveImage.filename_prefix`，得到 `Qwen21_2K_Logo` / `Qwen21_2K_NoLogo` 这样的前缀 |
| `final_width` / `final_height` (INT) | → 采样之后 `ImageScale` 的 `width` / `height`，把图缩回原图比例 |

### 典型接法

```
LoadImage ──┬─> QwenUpscalePreset ──megapixels──> ImageScaleToTotalPixels ──> GetImageSize ──> EmptyLatentImage
            │        ├──prompt──────────────────> TextEncodeQwenImage21（resolution = 0）
            │        ├──prefix──────────────────> SaveImage.filename_prefix
            │        └──final_width/height──────> ImageScale（采样后缩回原比例）──> SaveImage
            └──────────────────────────────────> TextEncodeQwenImage21.images.image_1
```

## 为什么需要 final_width / final_height（比例会变的问题）

Qwen-Image 2.1 的画布必须是 **32 的倍数**：`ImageScaleToTotalPixels` 的 `resolution_steps` 取整和
`TextEncodeQwenImage21` 缩放参考图的公式都按 32 取整。所以 919×931 这种原图在 1.5K 档会变成
**1536×1536**（横向被拉宽约 1.3%），直接保存就是变形的。官方文档也提醒：编辑时采样画布要贴近
（和）参考图缩放后的尺寸，否则 "the edit can shift"。完整做法：

不需要动参考图分辨率：保留 `TextEncodeQwenImage21` 的 `resolution` 默认值（1024）即可，速度不变。
只要在采样之后加一个 `ImageScale`，`width` / `height` 接 `final_width` / `final_height`，`crop` 用 `disabled`，
把图缩回原图的精确比例。

实测（源图 919×931，1.5K 档）：修前输出 1536×1536、logo 外圈宽高比 1.0125；修后输出 1526×1546、
外圈宽高比 0.9965（原图 0.9977）。2K 档输出 2035×2061。

## 注意

- Logo 图别选「关」：通用提示词里没有"保持纯平涂/矢量感"的要求，实测会把 Logo 画糊、带网格纹。这档是给照片和插画用的。
- `TextEncodeQwenImage21` 的 `resolution` 保持默认 1024 就行。调大（比如 1536/2048）会让模型看到更清楚的参考图，但 2K 档耗时翻倍（实测 55s → 100s）；比例问题由 `final_width` / `final_height` 解决，不用动它。

## 兼容性

- 在 ComfyUI 0.48.0 上测过；纯后端节点，没有前端代码。
- 只用 ComfyUI 自带 API，不依赖其它自定义节点包。

## License

MIT
