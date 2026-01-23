import { COLOR_OPTIONS } from "@/constants"
export interface ColorPickerProps {
  label?: string
  value: string
  onChange: (value: string) => void
  className?: string
}
/**
 * Color picker component with predefined color options
 */
export function ColorPicker({ label, value, onChange, className = "" }: ColorPickerProps) {
  return (
    <div className={className}>
      {label && (
        <label className="block text-[10px] font-bold uppercase tracking-widest text-zinc-500 mb-2">
          {label}
        </label>
      )}
      <div className="grid grid-cols-5 gap-2">
        {COLOR_OPTIONS.map((color) => (
          <button
            key={color.value}
            type="button"
            aria-pressed={value === color.value}
            onClick={() => onChange(color.value)}
            className={`aspect-square rounded-sm border-2 transition-all focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-offset-2 focus-visible:ring-offset-black motion-reduce:transition-none ${value === color.value ? "border-white scale-110" : "border-zinc-800 hover:border-zinc-600"}`}
            style={{
              backgroundColor: color.hex,
            }}
            title={color.name}
            aria-label={`Select ${color.name} color`}
          />
        ))}
      </div>
    </div>
  )
}
