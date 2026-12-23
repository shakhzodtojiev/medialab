import numpy as np
from PIL import Image, ImageDraw

from src.media.ai_inpaint import AIWatermarkRemover

BOX = (200, 140, 880, 220)  # a line of white text on a grey 1080x1920 frame


def test_the_box_of_the_job_is_what_gets_repainted():
    remover = AIWatermarkRemover(BOX)
    assert remover.device.type in ["cuda", "mps", "cpu"]
    inside = remover.mask_np[BOX[1] - remover.y0:BOX[3] - remover.y0, BOX[0] - remover.x0:BOX[2] - remover.x0]
    assert inside.all() and remover.mask_np.sum() == inside.size

    frame = Image.new("RGB", (1080, 1920), color=(120, 120, 120))
    ImageDraw.Draw(frame).rectangle([BOX[:2], BOX[2:]], fill=(255, 255, 255))
    cleaned = np.array(remover.inpaint_frame(frame)).astype(int)
    assert cleaned.shape == (1920, 1080, 3)
    text = cleaned[BOX[1] + 4:BOX[3] - 4, BOX[0] + 4:BOX[2] - 4]
    assert abs(text.mean() - 120) < 12, "the text is gone, the background is back"
    assert (cleaned[400:] == 120).all(), "the rest of the frame is untouched"


def test_a_mask_picture_narrows_the_box(tmp_path):
    whole = AIWatermarkRemover(BOX).mask_np
    letters = Image.new("L", (whole.shape[1], whole.shape[0]), 0)
    letters.paste(255, (40, 40, 90, 80))
    letters.save(tmp_path / "letters.png")
    remover = AIWatermarkRemover(BOX, mask_path=tmp_path / "letters.png")
    assert remover.mask_np.shape == whole.shape
    assert remover.mask_np.sum() == 50 * 40
