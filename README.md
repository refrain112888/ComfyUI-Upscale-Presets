# ComfyUI-Upscale-Presets

一个很小的 ComfyUI 自定义节点：把「放大尺寸档位」和「Logo / 普通图模式」做成下拉和开关，
并输出放大工作流要用的 `megapixels`、提示词和文件名前缀。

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
| `size` | `1K` / `1.5K` / `2K` → 输出 `megapixels` = 1.0 / 2.25 / 4.0。ComfyUI 里 1 MP = 1024×1024 像素，所以方形正好是 1024² / 1536² / 2048²，非方形按比例（实际尺寸还受 `resolution_steps` 取整影响）。 |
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

### 典型接法

```
LoadImage ──┐
            ├─> QwenUpscalePreset ──megapixels──> ImageScaleToTotalPixels ──> GetImageSize ──> EmptyLatentImage
            │        └──prompt─────────────────────> TextEncodeQwenImage21
            │        └──prefix─────────────────────> SaveImage.filename_prefix
```

完整例子见 [`examples/qwen21_logo_upscale.json`](examples/qwen21_logo_upscale.json)：把它拖进
ComfyUI（或放进 `user/default/workflows/`），LoadImage 换成自己的图就行。例子里用的是
Qwen-Image-2.1-Turbo 的 int8 量化模型（`qwen_image_2.1_turbo_int8_convrot.safetensors` /
`qwen3vl_8b_int8_convrot.safetensors` / `qwen_image_2.1_vae_bf16.safetensors`），没有的话改成自己的模型名。

## 注意

- Logo 图别选「关」：通用提示词里没有"保持纯平涂/矢量感"的要求，实测会把 Logo 画糊、带网格纹。这档是给照片和插画用的。
- `TextEncodeQwenImage21` 的 `resolution` 是喂给模型的参考图尺寸，默认 1024。2K 档下模型看到的参考图只有约 1 MP，细节基本靠它补；想要更保真可以把它也调到 2048（更吃显存、更慢）。

## 兼容性

- 在 ComfyUI 0.48.0 上测过；纯后端节点，没有前端代码。
- 只用 ComfyUI 自带 API，不依赖其它自定义节点包。

## License

MIT
