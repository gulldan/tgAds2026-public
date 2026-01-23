const PRESETS = ["Minimal", "Bold", "Elegant", "Neon", "Retro", "Corporate"] as const

export interface PresetsPanelProps {
  onApplyPreset: (preset: string) => void
}

/**
 * Panel for applying preset styles
 */
export function PresetsPanel({ onApplyPreset }: PresetsPanelProps) {
  return (
    <fieldset
      className="p-6 grid grid-cols-2 gap-3 bg-black/20 border-0"
      aria-label="Style presets"
    >
      {PRESETS.map((preset) => (
        <button
          key={preset}
          type="button"
          onClick={() => onApplyPreset(preset)}
          aria-label={`Apply ${preset} style preset`}
          className="p-4 border border-zinc-800 bg-black hover:border-blue-600 hover:bg-blue-600/5 transition-all motion-reduce:transition-none rounded-sm text-center group focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-offset-2 focus-visible:ring-offset-black"
        >
          <span className="text-xs font-bold uppercase tracking-wider text-zinc-400 group-hover:text-white">
            {preset}
          </span>
        </button>
      ))}
    </fieldset>
  )
}
