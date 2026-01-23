import { act, renderHook } from "@testing-library/react"
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest"
import { useLocalStorage } from "./useLocalStorage"

const localStorageMock = (() => {
  let store: Record<string, string> = {}
  return {
    getItem: vi.fn((key: string) => store[key] ?? null),
    setItem: vi.fn((key: string, value: string) => {
      store[key] = value
    }),
    removeItem: vi.fn((key: string) => {
      delete store[key]
    }),
    clear: vi.fn(() => {
      store = {}
    }),
  }
})()

Object.defineProperty(window, "localStorage", {
  value: localStorageMock,
})

describe("useLocalStorage", () => {
  beforeEach(() => {
    localStorageMock.clear()
    vi.clearAllMocks()
  })
  afterEach(() => {
    localStorageMock.clear()
    vi.clearAllMocks()
  })
  it("initializes with default value when key does not exist", () => {
    const { result } = renderHook(() => useLocalStorage("test-key", "default"))
    expect(result.current[0]).toBe("default")
  })
  it("initializes with stored value when key exists", () => {
    localStorageMock.getItem.mockReturnValueOnce(JSON.stringify("stored"))
    const { result } = renderHook(() => useLocalStorage("test-key", "default"))
    expect(result.current[0]).toBe("stored")
  })
  it("updates localStorage when value changes", () => {
    const { result } = renderHook(() => useLocalStorage("test-key", "initial"))
    act(() => {
      result.current[1]("updated")
    })
    expect(result.current[0]).toBe("updated")
    expect(localStorageMock.setItem).toHaveBeenCalledWith("test-key", JSON.stringify("updated"))
  })
  it("supports functional updates", () => {
    const { result } = renderHook(() => useLocalStorage("test-key", 0))
    act(() => {
      result.current[1]((prev) => prev + 1)
    })
    expect(result.current[0]).toBe(1)
  })
  it("removes value from localStorage", () => {
    const { result } = renderHook(() => useLocalStorage("test-key", "value"))
    act(() => {
      result.current[2]()
    })
    expect(result.current[0]).toBe("value")
    expect(localStorageMock.removeItem).toHaveBeenCalledWith("test-key")
  })
  it("handles complex objects", () => {
    const initialValue = {
      name: "test",
      count: 0,
    }
    const { result } = renderHook(() => useLocalStorage("test-key", initialValue))
    act(() => {
      result.current[1]({
        name: "updated",
        count: 1,
      })
    })
    expect(result.current[0]).toEqual({
      name: "updated",
      count: 1,
    })
  })
  it("handles JSON parse errors gracefully", () => {
    localStorageMock.getItem.mockReturnValueOnce("invalid-json")
    const { result } = renderHook(() => useLocalStorage("test-key", "default"))
    expect(result.current[0]).toBe("default")
  })
})
