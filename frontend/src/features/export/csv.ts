import type { EffectiveMarker, SymbolItem } from "../../lib/api/types";

export type CsvRow = {
  symbol: string;
  count: number;
  unitPrice: number;
  total: number;
};

export function buildRows(symbols: SymbolItem[], markers: EffectiveMarker[]): CsvRow[] {
  return symbols.map((symbol) => {
    const count = markers.filter((marker) => marker.symbol_id === symbol.id).length;
    const unitPrice = Number(symbol.unit_price);
    return {
      symbol: symbol.name,
      count,
      unitPrice,
      total: count * unitPrice
    };
  });
}

export function buildCsv(rows: CsvRow[]): string {
  const lines = ["Symbol,Count,Unit Price,Total"];
  for (const row of rows) {
    lines.push(`${row.symbol},${row.count},${row.unitPrice.toFixed(2)},${row.total.toFixed(2)}`);
  }
  return `${lines.join("\n")}\n`;
}
