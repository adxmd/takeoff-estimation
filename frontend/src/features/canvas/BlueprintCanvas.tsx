import { useEffect, useMemo, useRef, useState } from "react";
import { Image as KonvaImage, Layer, Rect, Stage } from "react-konva";
import useImage from "use-image";

import { imageBBoxToStageRect, normalizeRect, stageRectToImageBBox, stageRectToImageCrop } from "../../lib/geometry/coords";
import type { EffectiveMarker } from "../../lib/api/types";
import type { InteractionMode } from "../../lib/state/store";

type BlueprintCanvasProps = {
  imageUrl: string | null;
  pageWidth: number;
  pageHeight: number;
  markers: EffectiveMarker[];
  selectedSymbolId: string | null;
  symbolColors: Record<string, string>;
  mode: InteractionMode;
  onCropSelection: (bbox: { x: number; y: number; w: number; h: number }) => Promise<void>;
  onManualAdd: (bbox: { x1: number; y1: number; x2: number; y2: number }) => Promise<void>;
  onManualRemove: (bbox: { x1: number; y1: number; x2: number; y2: number }) => Promise<void>;
};

export function BlueprintCanvas({
  imageUrl,
  pageWidth,
  pageHeight,
  markers,
  selectedSymbolId,
  symbolColors,
  mode,
  onCropSelection,
  onManualAdd,
  onManualRemove
}: BlueprintCanvasProps) {
  const [image] = useImage(imageUrl ?? "");
  const containerRef = useRef<HTMLDivElement>(null);
  const [containerWidth, setContainerWidth] = useState(900);
  const [dragStart, setDragStart] = useState<{ x: number; y: number } | null>(null);
  const [dragEnd, setDragEnd] = useState<{ x: number; y: number } | null>(null);

  useEffect(() => {
    const update = () => {
      const width = containerRef.current?.clientWidth ?? 900;
      setContainerWidth(width);
    };
    update();
    window.addEventListener("resize", update);
    return () => window.removeEventListener("resize", update);
  }, []);

  const stageWidth = Math.max(300, containerWidth - 16);
  const imageScale = pageWidth > 0 ? Math.min(1, stageWidth / pageWidth) : 1;
  const stageHeight = Math.max(220, Math.round(pageHeight * imageScale));

  const draftRect = useMemo(() => {
    if (!dragStart || !dragEnd) {
      return null;
    }
    return normalizeRect(dragStart, dragEnd);
  }, [dragEnd, dragStart]);

  if (!imageUrl) {
    return (
      <div className="flex h-[420px] items-center justify-center rounded-2xl border border-dashed border-steel/30 bg-white/50 text-sm text-steel">
        Select a project and page to render canvas.
      </div>
    );
  }

  return (
    <div ref={containerRef} className="rounded-2xl border border-steel/25 bg-white p-2 shadow-card">
      <Stage
        width={stageWidth}
        height={stageHeight}
        onMouseDown={(event) => {
          const pointer = event.target.getStage()?.getPointerPosition();
          if (!pointer) {
            return;
          }
          setDragStart({ x: pointer.x, y: pointer.y });
          setDragEnd({ x: pointer.x, y: pointer.y });
        }}
        onMouseMove={(event) => {
          if (!dragStart) {
            return;
          }
          const pointer = event.target.getStage()?.getPointerPosition();
          if (!pointer) {
            return;
          }
          setDragEnd({ x: pointer.x, y: pointer.y });
        }}
        onMouseUp={async () => {
          if (!draftRect) {
            setDragStart(null);
            setDragEnd(null);
            return;
          }

          if (draftRect.width < 4 || draftRect.height < 4) {
            setDragStart(null);
            setDragEnd(null);
            return;
          }

          if (mode === "symbol_crop") {
            await onCropSelection(stageRectToImageCrop(draftRect, imageScale));
          } else if (mode === "manual_add") {
            await onManualAdd(stageRectToImageBBox(draftRect, imageScale));
          } else if (mode === "manual_remove") {
            await onManualRemove(stageRectToImageBBox(draftRect, imageScale));
          }

          setDragStart(null);
          setDragEnd(null);
        }}
      >
        <Layer>
          <KonvaImage image={image} width={pageWidth * imageScale} height={pageHeight * imageScale} />
        </Layer>

        <Layer>
          {markers.map((marker) => {
            const rect = imageBBoxToStageRect(marker.bbox, imageScale);
            const markerColor = symbolColors[marker.symbol_id] ?? "#bc4f42";
            const stroke = marker.source === "manual_add" ? "#2f6f5f" : markerColor;
            const isFocused = !selectedSymbolId || marker.symbol_id === selectedSymbolId;
            return (
              <Rect
                key={marker.marker_id}
                x={rect.x}
                y={rect.y}
                width={rect.width}
                height={rect.height}
                stroke={stroke}
                opacity={isFocused ? 0.95 : 0.4}
                strokeWidth={isFocused ? 2.4 : 1.2}
                onClick={async () => {
                  if (mode === "manual_remove") {
                    await onManualRemove(marker.bbox);
                  }
                }}
              />
            );
          })}

          {draftRect ? (
            <Rect
              x={draftRect.x}
              y={draftRect.y}
              width={draftRect.width}
              height={draftRect.height}
              stroke="#112d30"
              dash={[4, 4]}
              strokeWidth={1.2}
            />
          ) : null}
        </Layer>
      </Stage>
    </div>
  );
}
