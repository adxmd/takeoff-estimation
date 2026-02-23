import { useState } from "react";

import type { SymbolItem } from "../../lib/api/types";
import type { DetectionControls, InteractionMode } from "../../lib/state/store";

type SymbolPanelProps = {
  symbols: SymbolItem[];
  selectedSymbolId: string | null;
  controls: DetectionControls;
  mode: InteractionMode;
  onSelectSymbol: (symbolId: string | null) => void;
  onCreatePreset: (presetKey: string, name: string) => Promise<void>;
  onBeginCustomSymbol: (symbolName: string) => void;
  onUpdatePrice: (symbolId: string, unitPrice: number) => Promise<void>;
  onSetMode: (mode: InteractionMode) => void;
  onUpdateControls: (patch: Partial<DetectionControls>) => void;
  onRunDetect: () => Promise<void>;
};

export function SymbolPanel({
  symbols,
  selectedSymbolId,
  controls,
  mode,
  onSelectSymbol,
  onCreatePreset,
  onBeginCustomSymbol,
  onUpdatePrice,
  onSetMode,
  onUpdateControls,
  onRunDetect
}: SymbolPanelProps) {
  const [customName, setCustomName] = useState("Custom Symbol");
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState<string | null>(null);

  return (
    <section className="rounded-2xl border border-steel/25 bg-white/80 p-4 shadow-card backdrop-blur-sm">
      <div className="flex items-center justify-between gap-2">
        <h2 className="font-display text-lg text-ink">Symbols</h2>
        <button
          className={`rounded-md border px-2 py-1 text-xs ${
            selectedSymbolId ? "border-steel/30 text-steel" : "border-ink bg-sand text-ink"
          }`}
          onClick={() => onSelectSymbol(null)}
        >
          Show All
        </button>
      </div>

      <div className="mt-3 space-y-2">
        {symbols.map((symbol) => (
          <div
            key={symbol.id}
            className={`rounded-md border p-3 ${
              selectedSymbolId === symbol.id ? "border-ink bg-sand" : "border-steel/25 bg-white"
            }`}
          >
            <button className="w-full text-left" onClick={() => onSelectSymbol(symbol.id)}>
              <div className="text-sm font-semibold text-ink">{symbol.name}</div>
              <div className="text-xs uppercase tracking-wide text-steel">{symbol.source}</div>
            </button>
            <label className="mt-2 block text-xs text-steel">
              Unit Price
              <input
                className="mt-1 w-full rounded border border-steel/30 px-2 py-1 text-sm"
                type="number"
                min={0}
                step={0.01}
                value={symbol.unit_price}
                onChange={(event) => {
                  const next = Number(event.target.value);
                  if (!Number.isFinite(next)) {
                    return;
                  }
                  onUpdatePrice(symbol.id, next).catch((error: Error) => {
                    setMessage(error.message);
                  });
                }}
              />
            </label>
          </div>
        ))}
      </div>

      <div className="mt-4 grid grid-cols-2 gap-2">
        <button
          disabled={busy}
          className="rounded-md border border-steel/35 px-2 py-2 text-xs text-steel transition hover:bg-sand disabled:opacity-50"
          onClick={async () => {
            setBusy(true);
            setMessage(null);
            try {
              await onCreatePreset("duplex_outlet", "Outlet");
            } catch (error) {
              setMessage((error as Error).message);
            } finally {
              setBusy(false);
            }
          }}
        >
          Add Outlet Preset
        </button>
        <button
          disabled={busy}
          className="rounded-md border border-steel/35 px-2 py-2 text-xs text-steel transition hover:bg-sand disabled:opacity-50"
          onClick={async () => {
            setBusy(true);
            setMessage(null);
            try {
              await onCreatePreset("single_pole_switch", "Switch");
            } catch (error) {
              setMessage((error as Error).message);
            } finally {
              setBusy(false);
            }
          }}
        >
          Add Switch Preset
        </button>
      </div>

      <div className="mt-3 space-y-2 rounded-md border border-steel/20 bg-foam p-3">
        <input
          className="w-full rounded border border-steel/30 px-2 py-1 text-sm"
          value={customName}
          onChange={(event) => setCustomName(event.target.value)}
          placeholder="Custom symbol name"
        />
        <button
          className="w-full rounded-md bg-steel px-3 py-2 text-xs font-semibold text-white transition hover:bg-ink disabled:opacity-50"
          onClick={() => onBeginCustomSymbol(customName.trim() || "Custom Symbol")}
        >
          Draw Custom Symbol Crop
        </button>
      </div>

      <div className="mt-4 border-t border-steel/20 pt-4">
        <h3 className="text-sm font-semibold text-ink">Detection Controls</h3>
        <div className="mt-2 space-y-2">
          <label className="block text-xs text-steel">
            Threshold: {controls.threshold.toFixed(2)}
            <input
              className="mt-1 w-full"
              type="range"
              min={0.5}
              max={0.99}
              step={0.01}
              value={controls.threshold}
              onChange={(event) => onUpdateControls({ threshold: Number(event.target.value) })}
            />
          </label>

          <label className="block text-xs text-steel">
            Scale Min
            <input
              className="mt-1 w-full rounded border border-steel/30 px-2 py-1 text-sm"
              type="number"
              min={0.5}
              max={2}
              step={0.05}
              value={controls.scaleMin}
              onChange={(event) => onUpdateControls({ scaleMin: Number(event.target.value) })}
            />
          </label>

          <label className="block text-xs text-steel">
            Scale Max
            <input
              className="mt-1 w-full rounded border border-steel/30 px-2 py-1 text-sm"
              type="number"
              min={0.5}
              max={2}
              step={0.05}
              value={controls.scaleMax}
              onChange={(event) => onUpdateControls({ scaleMax: Number(event.target.value) })}
            />
          </label>
        </div>

        <div className="mt-3 grid grid-cols-3 gap-2">
          <button
            className={`rounded-md px-2 py-2 text-xs ${mode === "manual_add" ? "bg-ember text-white" : "bg-sand"}`}
            onClick={() => onSetMode(mode === "manual_add" ? "idle" : "manual_add")}
          >
            Manual Add
          </button>
          <button
            className={`rounded-md px-2 py-2 text-xs ${mode === "manual_remove" ? "bg-ember text-white" : "bg-sand"}`}
            onClick={() => onSetMode(mode === "manual_remove" ? "idle" : "manual_remove")}
          >
            Manual Remove
          </button>
          <button
            className="rounded-md bg-ink px-2 py-2 text-xs font-semibold text-white"
            onClick={() => {
              onRunDetect().catch((error: Error) => setMessage(error.message));
            }}
          >
            Run Detect
          </button>
        </div>
      </div>

      {message ? <p className="mt-3 text-xs text-ember">{message}</p> : null}
    </section>
  );
}
