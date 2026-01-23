import { useCallback, useRef, useState } from "react"
import { HISTORY_LIMIT } from "@/constants"

/**
 * Hook for managing undo/redo history
 * @param initialState - Initial state value
 * @returns History management functions and state
 */
export function useHistory<T>(initialState?: T) {
  const [history, setHistory] = useState<T[]>(() => (initialState ? [initialState] : []))
  const [currentIndex, setCurrentIndex] = useState(() => (initialState ? 0 : -1))
  const historyRef = useRef(history)
  const indexRef = useRef(currentIndex)
  const syncState = useCallback((nextHistory: T[], nextIndex: number) => {
    historyRef.current = nextHistory
    indexRef.current = nextIndex
    setHistory(nextHistory)
    setCurrentIndex(nextIndex)
  }, [])
  const canUndo = currentIndex > 0
  const canRedo = currentIndex >= 0 && currentIndex < history.length - 1
  const addToHistory = useCallback(
    (state: T) => {
      const base = historyRef.current.slice(0, indexRef.current + 1)
      const updated = [...base, state]
      const trimmed =
        updated.length > HISTORY_LIMIT ? updated.slice(updated.length - HISTORY_LIMIT) : updated
      const nextIndex = trimmed.length - 1
      syncState(trimmed, nextIndex)
    },
    [syncState],
  )
  const undo = useCallback(() => {
    const index = indexRef.current
    if (index <= 0) return null
    const nextIndex = index - 1
    const prevState = historyRef.current[nextIndex] ?? null
    syncState(historyRef.current, nextIndex)
    return prevState
  }, [syncState])
  const redo = useCallback(() => {
    const index = indexRef.current
    const historySnapshot = historyRef.current
    if (index < 0 || index >= historySnapshot.length - 1) return null
    const nextIndex = index + 1
    const nextState = historySnapshot[nextIndex] ?? null
    syncState(historySnapshot, nextIndex)
    return nextState
  }, [syncState])
  const reset = useCallback(() => {
    const nextHistory = initialState ? [initialState] : []
    const nextIndex = initialState ? 0 : -1
    syncState(nextHistory, nextIndex)
  }, [initialState, syncState])
  return {
    canUndo,
    canRedo,
    undo,
    redo,
    addToHistory,
    reset,
    currentState: currentIndex >= 0 ? history[currentIndex] : undefined,
  }
}
