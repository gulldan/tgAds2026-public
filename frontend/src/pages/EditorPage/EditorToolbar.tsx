import { ArrowLeft, Download, Redo, RotateCcw, Undo } from "lucide-react"
import { Button, IconButton } from "@/components/ui"
export interface EditorToolbarProps {
  canUndo: boolean
  canRedo: boolean
  onBack: () => void
  onUndo: () => void
  onRedo: () => void
  onReset: () => void
  onExport: () => void
}
/**
 * Editor toolbar with navigation and history controls
 */
export function EditorToolbar({
  canUndo,
  canRedo,
  onBack,
  onUndo,
  onRedo,
  onReset,
  onExport,
}: EditorToolbarProps) {
  return (
    <div className="flex items-center justify-between mb-6 pb-6 border-b border-white/10">
      <div className="flex items-center gap-6">
        <Button variant="ghost" size="sm" onClick={onBack} icon={ArrowLeft}>
          Назад
        </Button>
        <div className="h-6 w-px bg-zinc-800" />
        <div className="flex gap-2">
          <IconButton icon={Undo} label="Undo" disabled={!canUndo} onClick={onUndo} />
          <IconButton icon={Redo} label="Redo" disabled={!canRedo} onClick={onRedo} />
          <IconButton icon={RotateCcw} label="Reset" onClick={onReset} />
        </div>
      </div>

      <div className="flex items-center gap-4">
        <div className="flex items-center gap-2 bg-zinc-900 p-1 rounded-sm border border-zinc-800">
          <Button variant="secondary" size="sm">
            1200×600
          </Button>
          <Button variant="ghost" size="sm">
            Square
          </Button>
          <Button variant="ghost" size="sm">
            Story
          </Button>
        </div>
        <Button variant="primary" size="md" icon={Download} onClick={onExport}>
          Экспорт
        </Button>
      </div>
    </div>
  )
}
