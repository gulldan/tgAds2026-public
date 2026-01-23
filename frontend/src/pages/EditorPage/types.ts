import type { Background, Layer } from "@/types"
export interface EditorState {
  layers: Layer[]
  activeLayerId: string
  background: Background
}
export type SectionId = "layers" | "typography" | "background" | "presets"
