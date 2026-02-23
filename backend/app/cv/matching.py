from dataclasses import dataclass

import cv2
import numpy as np


@dataclass(slots=True)
class Detection:
    x1: int
    y1: int
    x2: int
    y2: int
    confidence: float

    def to_dict(self) -> dict[str, int | float]:
        return {
            "x1": self.x1,
            "y1": self.y1,
            "x2": self.x2,
            "y2": self.y2,
            "confidence": self.confidence,
        }


def _iou(a: Detection, b: Detection) -> float:
    inter_x1 = max(a.x1, b.x1)
    inter_y1 = max(a.y1, b.y1)
    inter_x2 = min(a.x2, b.x2)
    inter_y2 = min(a.y2, b.y2)

    inter_w = max(0, inter_x2 - inter_x1)
    inter_h = max(0, inter_y2 - inter_y1)
    inter_area = inter_w * inter_h
    if inter_area == 0:
        return 0.0

    area_a = (a.x2 - a.x1) * (a.y2 - a.y1)
    area_b = (b.x2 - b.x1) * (b.y2 - b.y1)
    denom = area_a + area_b - inter_area
    if denom <= 0:
        return 0.0
    return inter_area / denom


def apply_nms(detections: list[Detection], iou_threshold: float = 0.3) -> list[Detection]:
    if not detections:
        return []

    sorted_boxes = sorted(detections, key=lambda item: item.confidence, reverse=True)
    kept: list[Detection] = []

    while sorted_boxes:
        best = sorted_boxes.pop(0)
        kept.append(best)
        sorted_boxes = [candidate for candidate in sorted_boxes if _iou(best, candidate) < iou_threshold]

    return kept


def _resize_template(template: np.ndarray, scale: float) -> np.ndarray:
    return cv2.resize(template, None, fx=scale, fy=scale, interpolation=cv2.INTER_LINEAR)


def multi_scale_template_match(
    image: np.ndarray,
    template: np.ndarray,
    threshold: float,
    scale_min: float,
    scale_max: float,
    num_scales: int,
    nms_iou: float,
) -> list[Detection]:
    if image.ndim != 2:
        raise ValueError("image must be grayscale")
    if template.ndim != 2:
        raise ValueError("template must be grayscale")

    image_h, image_w = image.shape[:2]
    candidate_boxes: list[Detection] = []

    for scale in np.linspace(scale_min, scale_max, num_scales):
        resized_template = _resize_template(template, float(scale))
        template_h, template_w = resized_template.shape[:2]

        if template_h < 2 or template_w < 2:
            continue
        if template_h > image_h or template_w > image_w:
            continue

        score_map = cv2.matchTemplate(image, resized_template, cv2.TM_CCOEFF_NORMED)
        ys, xs = np.where(score_map >= threshold)

        for y, x in zip(ys, xs, strict=True):
            confidence = float(score_map[y, x])
            candidate_boxes.append(
                Detection(
                    x1=int(x),
                    y1=int(y),
                    x2=int(x + template_w),
                    y2=int(y + template_h),
                    confidence=confidence,
                )
            )

    return apply_nms(candidate_boxes, iou_threshold=nms_iou)
