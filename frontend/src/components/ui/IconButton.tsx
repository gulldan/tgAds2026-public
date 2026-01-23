import type { LucideIcon } from "lucide-react"
import type React from "react"
export interface IconButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  icon: LucideIcon
  label: string
  variant?: "default" | "ghost" | "danger"
  size?: "sm" | "md" | "lg"
}
/**
 * Icon-only button with accessible label
 */
export function IconButton({
  icon: Icon,
  label,
  variant = "default",
  size = "md",
  className = "",
  ...props
}: IconButtonProps) {
  const variantStyles = {
    default: "text-zinc-400 hover:text-white hover:bg-white/10",
    ghost: "text-zinc-500 hover:text-white",
    danger: "text-zinc-400 hover:text-red-500 hover:bg-red-500/20",
  }
  const sizeStyles = {
    sm: "p-1",
    md: "p-1.5",
    lg: "p-2",
  }
  const iconSizes = {
    sm: "h-3 w-3",
    md: "h-4 w-4",
    lg: "h-5 w-5",
  }
  return (
    <button
      type="button"
      aria-label={label}
      title={label}
      className={`rounded-sm transition-colors ${variantStyles[variant]} ${sizeStyles[size]} ${className}`}
      {...props}
    >
      <Icon className={iconSizes[size]} />
    </button>
  )
}
