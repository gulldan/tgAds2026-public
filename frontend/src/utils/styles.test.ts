import { describe, expect, it } from "vitest"
import type { Background } from "@/types"
import { cn, getBackgroundStyle, getPatternStyle } from "./styles"

describe("getBackgroundStyle", () => {
  it("returns solid background color", () => {
    const background: Background = {
      type: "solid",
      color1: "blue-600",
      color2: "purple-600",
      angle: 45,
      pattern: "none",
    }
    const style = getBackgroundStyle(background)
    expect(style).toEqual({
      backgroundColor: "#2563eb",
    })
  })
  it("returns gradient background", () => {
    const background: Background = {
      type: "gradient",
      color1: "blue-600",
      color2: "purple-600",
      angle: 90,
      pattern: "none",
    }
    const style = getBackgroundStyle(background)
    expect(style.background).toContain("linear-gradient")
    expect(style.background).toContain("90deg")
  })
  it("handles unknown color by using it directly", () => {
    const background: Background = {
      type: "solid",
      color1: "#custom",
      color2: "purple-600",
      angle: 45,
      pattern: "none",
    }
    const style = getBackgroundStyle(background)
    expect(style).toEqual({
      backgroundColor: "#custom",
    })
  })
})
describe("getPatternStyle", () => {
  it("returns dots pattern", () => {
    const style = getPatternStyle("dots")
    expect(style.backgroundImage).toContain("radial-gradient")
  })
  it("returns grid pattern", () => {
    const style = getPatternStyle("grid")
    expect(style.backgroundImage).toContain("linear-gradient")
  })
  it("returns lines pattern", () => {
    const style = getPatternStyle("lines")
    expect(style.backgroundImage).toContain("repeating-linear-gradient")
  })
  it("returns empty object for none pattern", () => {
    const style = getPatternStyle("none")
    expect(style).toEqual({})
  })
})
describe("cn", () => {
  it("combines multiple class names", () => {
    expect(cn("class1", "class2", "class3")).toBe("class1 class2 class3")
  })
  it("filters out falsy values", () => {
    expect(cn("class1", false, "class2", undefined, "class3")).toBe("class1 class2 class3")
  })
  it("handles empty input", () => {
    expect(cn()).toBe("")
  })
})
