import numpy as np

from app.cv.matching import Detection, apply_nms, multi_scale_template_match


def test_apply_nms_deduplicates_overlap() -> None:
    detections = [
        Detection(x1=10, y1=10, x2=40, y2=40, confidence=0.95),
        Detection(x1=12, y1=12, x2=38, y2=38, confidence=0.90),
        Detection(x1=90, y1=90, x2=120, y2=120, confidence=0.89),
    ]

    kept = apply_nms(detections, iou_threshold=0.3)

    assert len(kept) == 2
    assert kept[0].confidence == 0.95


def test_multiscale_template_match_detects_scaled_symbol() -> None:
    image = np.full((200, 200), 255, dtype=np.uint8)
    image[70:110, 80:120] = 0

    template = np.full((32, 32), 255, dtype=np.uint8)
    template[2:30, 2:30] = 0

    detections = multi_scale_template_match(
        image=image,
        template=template,
        threshold=0.7,
        scale_min=0.8,
        scale_max=1.4,
        num_scales=9,
        nms_iou=0.3,
    )

    assert detections
    best = max(detections, key=lambda d: d.confidence)
    assert best.x1 <= 85
    assert best.y1 <= 75
    assert best.x2 >= 115
    assert best.y2 >= 105
