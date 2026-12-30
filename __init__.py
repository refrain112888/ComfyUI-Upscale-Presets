"""Qwen 2.1 放大预设：尺寸档位（1K / 1.5K / 2K）+ Logo / 普通图 提示词切换。

一个节点同时给出这些：
  - megapixels：喂给 ImageScaleToTotalPixels.megapixels。
    ComfyUI 里 1 MP = 1024*1024 像素，所以 1.0 / 2.25 / 4.0 对应
    方形 1024² / 1536² / 2048²。
  - prompt：按 logo 开关选 logo 提示词或普通图提示词。
  - prefix：SaveImage 用的文件名前缀，自动带上尺寸和模式。
  - final_width / final_height：按原图长宽比算出的「精确比例」输出尺寸。
    Qwen-Image 2.1 的画布必须取 32 的倍数（ImageScaleToTotalPixels 和
    TextEncodeQwenImage21 都会这样取整），例如 919×931 在 1.5K 档会变成
    1536×1536，图就被横向拉宽了约 1.3%。采样完成后用这两个尺寸把结果
    缩回原比例即可（ImageScale，crop=disabled）。
"""

import math

SIZE_TABLE = {"1K": 1.0, "1.5K": 2.25, "2K": 4.0}

LOGO_PROMPT = (
    "将参考图高清放大到{size}。严格保持原图的图标形状、所有中文文字、英文字母、排版、比例、"
    "颜色和背景不变。去除JPEG模糊、边缘毛刺和压缩噪点，让轮廓干净平滑，像清晰的矢量图；"
    "色块保持纯平涂。不要重画、遮挡或改写任何文字，不要添加3D、阴影、渐变、纹理、颗粒、"
    "描边、额外元素，也不要裁掉任何内容。"
)

NORMAL_PROMPT = (
    "将参考图高清放大到{size}。严格保持原图的构图、主体形状、透视关系、光影方向、所有文字内容"
    "与排版、比例和颜色不变。只提升清晰度与细节质量：去除JPEG压缩噪点、模糊、锯齿和边缘毛刺，"
    "让轮廓干净、材质与纹理自然清晰。不要重画、改写或删改任何文字，不要添加原图没有的元素，"
    "不要改变画面风格，也不要裁切内容。"
)


class QwenUpscalePreset:
    CATEGORY = "Qwen"
    FUNCTION = "apply"
    # 前三个输出保持老顺序，链接不用改；新尺寸追加在最后
    RETURN_TYPES = ("FLOAT", "STRING", "STRING", "INT", "INT")
    RETURN_NAMES = ("megapixels", "prompt", "prefix", "final_width", "final_height")

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "image": (
                    "IMAGE",
                    {"tooltip": "原图。只用来读长宽比，按它算出精确比例的最终尺寸。"},
                ),
                "size": (
                    list(SIZE_TABLE.keys()),
                    {
                        "default": "2K",
                        "tooltip": "输出像素预算：1K≈1024²、1.5K≈1536²、2K≈2048²（方形），非方形按比例。",
                    },
                ),
                "logo": (
                    "BOOLEAN",
                    {
                        "default": True,
                        "label_on": "Logo/图标",
                        "label_off": "普通图片",
                        "tooltip": "开 = 用 Logo/图标 提示词（矢量感、纯平涂、不加元素）；关 = 用普通图片放大提示词。",
                    },
                ),
                "prompt_logo": ("STRING", {"multiline": True, "default": LOGO_PROMPT}),
                "prompt_normal": ("STRING", {"multiline": True, "default": NORMAL_PROMPT}),
            }
        }

    def apply(self, image, size, logo, prompt_logo, prompt_normal):
        megapixels = SIZE_TABLE[size]
        prompt = (prompt_logo if logo else prompt_normal).replace("{size}", size)
        prefix = "Qwen21_%s_%s" % (size, "Logo" if logo else "NoLogo")

        # IMAGE 是 [batch, height, width, channels]
        height, width = image.shape[1], image.shape[2]
        scale = math.sqrt(megapixels * 1024 * 1024 / (width * height))
        final_width = max(1, int(round(width * scale)))
        final_height = max(1, int(round(height * scale)))

        return (megapixels, prompt, prefix, final_width, final_height)


NODE_CLASS_MAPPINGS = {"QwenUpscalePreset": QwenUpscalePreset}
NODE_DISPLAY_NAME_MAPPINGS = {"QwenUpscalePreset": "Qwen 放大预设 (1K/1.5K/2K · Logo)"}
