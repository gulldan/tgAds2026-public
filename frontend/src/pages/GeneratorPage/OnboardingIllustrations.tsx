/**
 * SVG illustrations for onboarding steps
 * Minimalist style with purple accents matching the app theme
 */

interface IllustrationProps {
  className?: string
}

/**
 * Step 1: Describe your idea - shows a text input with sparkles
 */
export function DescribeIdeaIllustration({ className = "" }: IllustrationProps) {
  return (
    <svg
      viewBox="0 0 120 80"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      role="img"
      aria-label="Describe your idea"
    >
      {/* Text input box */}
      <rect
        x="10"
        y="20"
        width="80"
        height="40"
        rx="8"
        fill="#27272a"
        stroke="#3f3f46"
        strokeWidth="1.5"
      />
      {/* Text lines */}
      <rect x="18" y="32" width="40" height="4" rx="2" fill="#a855f7" />
      <rect x="18" y="42" width="28" height="4" rx="2" fill="#52525b" />
      {/* Cursor */}
      <rect x="62" y="30" width="2" height="12" rx="1" fill="#a855f7">
        <animate attributeName="opacity" values="1;0;1" dur="1s" repeatCount="indefinite" />
      </rect>
      {/* Sparkles */}
      <circle cx="100" cy="25" r="3" fill="#a855f7">
        <animate attributeName="opacity" values="0.3;1;0.3" dur="2s" repeatCount="indefinite" />
      </circle>
      <circle cx="108" cy="35" r="2" fill="#c084fc">
        <animate
          attributeName="opacity"
          values="0.5;1;0.5"
          dur="2s"
          begin="0.5s"
          repeatCount="indefinite"
        />
      </circle>
      <circle cx="95" cy="42" r="2.5" fill="#e9d5ff">
        <animate
          attributeName="opacity"
          values="0.4;1;0.4"
          dur="2s"
          begin="1s"
          repeatCount="indefinite"
        />
      </circle>
      {/* Star sparkle */}
      <path d="M105 50 L106 53 L109 54 L106 55 L105 58 L104 55 L101 54 L104 53 Z" fill="#a855f7">
        <animate
          attributeName="opacity"
          values="0.2;1;0.2"
          dur="1.5s"
          begin="0.3s"
          repeatCount="indefinite"
        />
      </path>
    </svg>
  )
}

/**
 * Step 2: Add reference - shows image upload with dashed border
 */
export function AddReferenceIllustration({ className = "" }: IllustrationProps) {
  return (
    <svg
      viewBox="0 0 120 80"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      role="img"
      aria-label="Add reference image"
    >
      {/* Upload zone */}
      <rect
        x="15"
        y="10"
        width="60"
        height="60"
        rx="10"
        fill="#27272a"
        stroke="#3f3f46"
        strokeWidth="1.5"
        strokeDasharray="6 4"
      />
      {/* Image icon */}
      <rect x="30" y="28" width="30" height="24" rx="4" fill="#3f3f46" />
      <circle cx="38" cy="36" r="4" fill="#52525b" />
      <path d="M32 48 L40 40 L48 46 L54 38 L58 48 Z" fill="#52525b" />
      {/* Upload arrow */}
      <circle cx="95" cy="40" r="18" fill="#7c3aed" fillOpacity="0.2" />
      <path
        d="M95 32 L95 48 M88 39 L95 32 L102 39"
        stroke="#a855f7"
        strokeWidth="2.5"
        strokeLinecap="round"
        strokeLinejoin="round"
      >
        <animate attributeName="opacity" values="0.5;1;0.5" dur="1.5s" repeatCount="indefinite" />
      </path>
    </svg>
  )
}

/**
 * Step 3: Generate - shows magic wand creating a banner
 */
export function GenerateIllustration({ className = "" }: IllustrationProps) {
  return (
    <svg
      viewBox="0 0 120 80"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      className={className}
      role="img"
      aria-label="Generate banner"
    >
      {/* Banner result */}
      <rect
        x="35"
        y="15"
        width="50"
        height="50"
        rx="8"
        fill="#27272a"
        stroke="#3f3f46"
        strokeWidth="1.5"
      />
      {/* Banner content - gradient simulation */}
      <rect x="40" y="20" width="40" height="30" rx="4" fill="url(#bannerGradient)" />
      {/* Banner text placeholder */}
      <rect x="43" y="54" width="24" height="3" rx="1.5" fill="#52525b" />
      {/* Magic wand */}
      <g transform="rotate(-45 20 55)">
        <rect x="5" y="50" width="30" height="6" rx="2" fill="#a855f7" />
        <rect x="5" y="50" width="8" height="6" rx="2" fill="#c084fc" />
      </g>
      {/* Magic particles */}
      <circle cx="55" cy="35" r="2" fill="#e9d5ff">
        <animate attributeName="opacity" values="0;1;0" dur="1s" repeatCount="indefinite" />
        <animate attributeName="r" values="1;3;1" dur="1s" repeatCount="indefinite" />
      </circle>
      <circle cx="65" cy="28" r="1.5" fill="#c084fc">
        <animate
          attributeName="opacity"
          values="0;1;0"
          dur="1s"
          begin="0.2s"
          repeatCount="indefinite"
        />
      </circle>
      <circle cx="72" cy="38" r="2" fill="#a855f7">
        <animate
          attributeName="opacity"
          values="0;1;0"
          dur="1s"
          begin="0.4s"
          repeatCount="indefinite"
        />
      </circle>
      <circle cx="50" cy="42" r="1.5" fill="#e9d5ff">
        <animate
          attributeName="opacity"
          values="0;1;0"
          dur="1s"
          begin="0.6s"
          repeatCount="indefinite"
        />
      </circle>
      {/* Gradient definition */}
      <defs>
        <linearGradient
          id="bannerGradient"
          x1="40"
          y1="20"
          x2="80"
          y2="50"
          gradientUnits="userSpaceOnUse"
        >
          <stop stopColor="#7c3aed" />
          <stop offset="1" stopColor="#2563eb" />
        </linearGradient>
      </defs>
    </svg>
  )
}
