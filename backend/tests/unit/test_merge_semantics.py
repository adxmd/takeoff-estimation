from app.core.config import settings
from app.cv.geometry import bbox_iou
from app.models.schemas import BBox


def test_bbox_iou_non_overlap() -> None:
    a = BBox(x1=0, y1=0, x2=10, y2=10)
    b = BBox(x1=20, y1=20, x2=30, y2=30)
    assert bbox_iou(a, b) == 0.0


def test_manual_remove_threshold_logic() -> None:
    candidate = BBox(x1=10, y1=10, x2=50, y2=50)
    removal = BBox(x1=15, y1=15, x2=48, y2=48)

    assert bbox_iou(candidate, removal) >= settings.manual_remove_iou
