import type { LucideIcon } from "lucide-react"
import type React from "react"
export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "ghost" | "danger"
  size?: "sm" | "md" | "lg"
  icon?: LucideIcon | undefined
  iconPosition?: "left" | "right"
  fullWidth?: boolean
}
/**
 * Reusable button component with multiple variants and sizes
 */
export function Button({
  children,
  variant = "primary",
  size = "md",
  icon: Icon,
  iconPosition = "left",
  fullWidth = false,
  className = "",
  disabled,
  ...props
}: ButtonProps) {
  const baseStyles =
    "inline-flex items-center justify-center font-bold uppercase tracking-widest transition-all rounded-sm focus:outline-none focus-visible:ring-2 focus-visible:ring-blue-500 focus-visible:ring-offset-2 focus-visible:ring-offset-black motion-reduce:transition-none"
  const variantStyles = {
    primary: "bg-blue-600 text-white hover:bg-blue-500 disabled:opacity-50",
    secondary:
      "bg-zinc-900 text-white border border-zinc-800 hover:bg-zinc-800 hover:border-zinc-700",
    ghost: "text-zinc-400 hover:text-white hover:bg-white/5",
    danger: "bg-red-600 text-white hover:bg-red-500 disabled:opacity-50",
  }
  const sizeStyles = {
    sm: "px-3 py-1.5 text-[10px]",
    md: "px-4 py-2 text-xs",
    lg: "px-6 py-3 text-sm",
  }
  const widthStyles = fullWidth ? "w-full" : ""
  return (
    <button
      type="button"
      disabled={disabled}
      className={`${baseStyles} ${variantStyles[variant]} ${sizeStyles[size]} ${widthStyles} ${className}`}
      {...props}
    >
      {Icon && iconPosition === "left" && <Icon className="h-4 w-4 mr-2" />}
      {children}
      {Icon && iconPosition === "right" && <Icon className="h-4 w-4 ml-2" />}
    </button>
  )
}
