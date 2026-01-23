import { useCallback, useState } from "react"

/**
 * Hook for managing boolean toggle state
 * @param initialValue - Initial boolean value
 * @returns Tuple of [value, toggle, setValue]
 */
export function useToggle(initialValue = false): [boolean, () => void, (value: boolean) => void] {
  const [value, setValue] = useState(initialValue)
  const toggle = useCallback(() => {
    setValue((prev) => !prev)
  }, [])
  return [value, toggle, setValue]
}
