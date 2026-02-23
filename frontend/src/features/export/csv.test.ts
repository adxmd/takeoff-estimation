import { describe, expect, it } from "vitest";

import { buildCsv, buildRows } from "./csv";

describe("csv export", () => {
  it("builds count and total rows", () => {
    const symbols = [
      {
        id: "sym-a",
        project_id: "p",
        name: "Outlet",
        source: "preset",
        template_path: "",
        template_page_id: null,
        template_bbox: null,
        unit_price: "3.5",
        is_active: true,
        created_at: ""
      }
    ] as const;

    const markers = [
      {
        page_id: "page-1",
        symbol_id: "sym-a",
        marker_id: "m1",
        source: "ai",
        bbox: { x1: 1, y1: 1, x2: 10, y2: 10 },
        confidence: 0.9
      },
      {
        page_id: "page-1",
        symbol_id: "sym-a",
        marker_id: "m2",
        source: "manual_add",
        bbox: { x1: 11, y1: 11, x2: 20, y2: 20 },
        confidence: null
      }
    ] as const;

    const rows = buildRows([...symbols], [...markers]);
    expect(rows[0]).toEqual({
      symbol: "Outlet",
      count: 2,
      unitPrice: 3.5,
      total: 7
    });

    const csv = buildCsv(rows);
    expect(csv).toContain("Symbol,Count,Unit Price,Total");
    expect(csv).toContain("Outlet,2,3.50,7.00");
  });
});
