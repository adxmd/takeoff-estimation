import { buildCsv, buildRows } from "./csv";
import type { EffectiveMarker, SymbolItem } from "../../lib/api/types";

type ExportPanelProps = {
  symbols: SymbolItem[];
  markers: EffectiveMarker[];
};

export function ExportPanel({ symbols, markers }: ExportPanelProps) {
  const rows = buildRows(symbols, markers);
  const grandTotal = rows.reduce((sum, row) => sum + row.total, 0);

  return (
    <section className="rounded-2xl border border-steel/25 bg-white/80 p-4 shadow-card backdrop-blur-sm">
      <h2 className="font-display text-lg text-ink">Export</h2>
      <div className="mt-3 space-y-2">
        {rows.map((row) => (
          <div key={row.symbol} className="rounded-md border border-steel/20 bg-white px-3 py-2 text-sm">
            <div className="flex justify-between">
              <span className="font-semibold text-ink">{row.symbol}</span>
              <span className="text-steel">{row.count} pcs</span>
            </div>
            <div className="mt-1 text-xs text-steel">
              ${row.unitPrice.toFixed(2)} each • ${row.total.toFixed(2)} total
            </div>
          </div>
        ))}
      </div>
      <div className="mt-3 rounded-md bg-sand px-3 py-2 text-sm font-semibold text-ink">
        Grand Total: ${grandTotal.toFixed(2)}
      </div>
      <button
        className="mt-3 w-full rounded-md bg-ink px-4 py-2 text-sm font-semibold text-white"
        onClick={() => {
          const csv = buildCsv(rows);
          const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
          const url = URL.createObjectURL(blob);
          const link = document.createElement("a");
          link.href = url;
          link.setAttribute("download", "takeoff.csv");
          document.body.appendChild(link);
          link.click();
          document.body.removeChild(link);
          URL.revokeObjectURL(url);
        }}
      >
        Export CSV
      </button>
    </section>
  );
}
