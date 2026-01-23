import { useCallback, useRef, useState } from "react"

interface UseProgressSimulationResult {
  progress: number
  start: (variantsCount?: number) => void
  stop: () => void
  complete: () => void
  reset: () => void
}

/**
 * Shared hook for progress simulation during async operations.
 * Progress speed adjusts based on the number of variants being generated.
 */
export function useProgressSimulation(): UseProgressSimulationResult {
  const [progress, setProgress] = useState(0)
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null)

  const stop = useCallback(() => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current)
      intervalRef.current = null
    }
  }, [])

  const start = useCallback(
    (variantsCount = 1) => {
      setProgress(0)
      stop()
      // Adjust step size based on number of variants
      // More variants = slower progress (smaller step)
      // Base: 10% per 200ms for 1 variant, proportionally slower for more
      const step = Math.max(1, 10 / variantsCount)
      intervalRef.current = setInterval(() => {
        setProgress((prev) => (prev >= 90 ? prev : Math.min(90, prev + step)))
      }, 200)
    },
    [stop],
  )

  const complete = useCallback(() => {
    stop()
    setProgress(100)
  }, [stop])

  const reset = useCallback(() => {
    stop()
    setProgress(0)
  }, [stop])

  return { progress, start, stop, complete, reset }
}
