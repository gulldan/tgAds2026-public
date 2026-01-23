import { act, renderHook } from "@testing-library/react"
import { describe, expect, it } from "vitest"
import { useHistory } from "./useHistory"

describe("useHistory", () => {
  it("initializes with no history", () => {
    const { result } = renderHook(() => useHistory<number>())
    expect(result.current.canUndo).toBe(false)
    expect(result.current.canRedo).toBe(false)
  })
  it("initializes with initial state", () => {
    const { result } = renderHook(() => useHistory<number>(1))
    expect(result.current.currentState).toBe(1)
  })
  it("adds to history", () => {
    const { result } = renderHook(() => useHistory<number>(1))
    act(() => {
      result.current.addToHistory(2)
    })
    expect(result.current.canUndo).toBe(true)
    expect(result.current.canRedo).toBe(false)
  })
  it("performs undo", () => {
    const { result } = renderHook(() => useHistory<number>(1))
    act(() => {
      result.current.addToHistory(2)
      result.current.addToHistory(3)
    })
    act(() => {
      const prevState = result.current.undo()
      expect(prevState).toBe(2)
    })
    expect(result.current.canUndo).toBe(true)
    expect(result.current.canRedo).toBe(true)
  })
  it("performs redo", () => {
    const { result } = renderHook(() => useHistory<number>(1))
    act(() => {
      result.current.addToHistory(2)
      result.current.undo()
    })
    act(() => {
      const nextState = result.current.redo()
      expect(nextState).toBe(2)
    })
    expect(result.current.canRedo).toBe(false)
  })
  it("resets history", () => {
    const { result } = renderHook(() => useHistory<number>(1))
    act(() => {
      result.current.addToHistory(2)
      result.current.addToHistory(3)
    })
    act(() => {
      result.current.reset()
    })
    expect(result.current.currentState).toBe(1)
    expect(result.current.canUndo).toBe(false)
  })
})
