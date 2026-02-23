import { describe, expect, it } from "vitest";

import { imageBBoxToStageRect, normalizeRect, stageRectToImageBBox } from "./coords";

describe("geometry mapping", () => {
  it("normalizes drag rectangle", () => {
    const rect = normalizeRect({ x: 20, y: 35 }, { x: 5, y: 10 });
    expect(rect).toEqual({ x: 5, y: 10, width: 15, height: 25 });
  });

  it("maps stage rectangle to image bbox and back", () => {
    const stageRect = { x: 50, y: 25, width: 100, height: 80 };
    const bbox = stageRectToImageBBox(stageRect, 0.5);
    expect(bbox).toEqual({ x1: 100, y1: 50, x2: 300, y2: 210 });

    const roundTrip = imageBBoxToStageRect(bbox, 0.5);
    expect(roundTrip).toEqual({ x: 50, y: 25, width: 100, height: 80 });
  });
});
