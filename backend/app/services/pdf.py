import io
from dataclasses import dataclass

from pdf2image import convert_from_bytes
from PIL import Image


@dataclass(slots=True)
class RenderedPage:
    page_number: int
    width: int
    height: int
    full_png: bytes
    display_png: bytes


class PDFService:
    def __init__(self, display_max_width: int = 1800) -> None:
        self.display_max_width = display_max_width

    @staticmethod
    def _to_png_bytes(image: Image.Image) -> bytes:
        buf = io.BytesIO()
        image.save(buf, format="PNG")
        return buf.getvalue()

    def _make_display_variant(self, image: Image.Image) -> Image.Image:
        width, height = image.size
        if width <= self.display_max_width:
            return image
        ratio = self.display_max_width / width
        resized = image.resize((int(width * ratio), int(height * ratio)), Image.Resampling.BILINEAR)
        return resized

    def render_pdf(self, pdf_bytes: bytes, dpi: int) -> list[RenderedPage]:
        pil_pages = convert_from_bytes(pdf_bytes, dpi=dpi, fmt="png")
        rendered: list[RenderedPage] = []

        for index, image in enumerate(pil_pages, start=1):
            grayscale = image.convert("L")
            full_png = self._to_png_bytes(grayscale)
            display_png = self._to_png_bytes(self._make_display_variant(grayscale))
            width, height = grayscale.size
            rendered.append(
                RenderedPage(
                    page_number=index,
                    width=width,
                    height=height,
                    full_png=full_png,
                    display_png=display_png,
                )
            )

        return rendered
