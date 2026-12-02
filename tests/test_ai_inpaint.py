import pytest
import numpy as np
import torch
from PIL import Image
from src.ai_inpaint import AIWatermarkRemover, NATIVE_X0, NATIVE_Y0, NATIVE_X1, NATIVE_Y1

def test_ai_watermark_remover_init():
    remover = AIWatermarkRemover()
    assert remover.model is not None
    assert remover.device.type in ["cuda", "mps", "cpu"]
    assert remover.mask_np.shape == (160, 768)

def test_inpaint_single_frame_native():
    remover = AIWatermarkRemover()
    img = Image.new("RGB", (1080, 1920), color=(120, 120, 120))
    from PIL import ImageDraw
    draw = ImageDraw.Draw(img)
    # Draw simulated white text inside native window
    draw.rectangle([(200, 140), (880, 220)], fill=(255, 255, 255))

    cleaned = remover.inpaint_frame(img)
    assert cleaned.size == (1080, 1920)

    cleaned_arr = np.array(cleaned)
    crop = cleaned_arr[NATIVE_Y0:NATIVE_Y1, NATIVE_X0:NATIVE_X1]
    assert crop.shape == (160, 768, 3)
