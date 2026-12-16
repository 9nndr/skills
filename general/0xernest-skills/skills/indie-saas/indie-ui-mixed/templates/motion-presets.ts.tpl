/**
 * motion-presets.ts — Motion for React variants
 * Generated from .design-system.md by indie-ui-mixed skill on {DATE}
 *
 * Import:
 *   npm install motion
 *
 * Note: Motion (motion.dev) replaces Framer Motion. Package is `motion`,
 * imports come from `motion/react`. Do NOT install `framer-motion`.
 *
 * Usage:
 *   import { motion, AnimatePresence } from 'motion/react'
 *   import { panel, dialog, listItem } from '@/lib/motion-presets'
 *
 *   <motion.div variants={panel} initial="initial" animate="animate" exit="exit">
 *     ...
 *   </motion.div>
 */

import type { Variants, Transition } from 'motion/react'

/* ============================================================
 * Timing primitives — tune from .design-system.md → motion.timings
 * ============================================================ */

const T = {
  // Snappy: hover, press
  snap: { duration: 0.08, ease: [0.4, 0, 1, 1] } satisfies Transition,
  // Quick: small element entrance (toast, tooltip)
  quick: { duration: 0.12, ease: [0.2, 0, 0, 1] } satisfies Transition,
  // Standard: dropdown, popover
  standard: { duration: 0.16, ease: [0.2, 0, 0, 1] } satisfies Transition,
  // Comfort: dialog, drawer
  comfort: { duration: 0.2, ease: [0.2, 0, 0, 1] } satisfies Transition,
  // Slow: ONLY for celebratory or hero animations on marketing
  slow: { duration: 0.32, ease: [0.2, 0, 0, 1] } satisfies Transition,

  // Spring presets — use sparingly
  springSnap: { type: 'spring', stiffness: 700, damping: 40 } satisfies Transition,
  springComfort: { type: 'spring', stiffness: 400, damping: 30 } satisfies Transition,
} as const

/* ============================================================
 * Panel — generic content panel entrance (cards, sections)
 * Usage: app dashboard sections, settings panels
 * ============================================================ */

export const panel: Variants = {
  initial: { opacity: 0, y: 6, scale: 0.995 },
  animate: { opacity: 1, y: 0, scale: 1, transition: T.standard },
  exit:    { opacity: 0, y: 4, scale: 0.995, transition: T.quick },
}

/* ============================================================
 * Dialog — center-anchored modal
 * Usage: shadcn Dialog, confirmation prompts
 * ============================================================ */

export const dialog: Variants = {
  initial: { opacity: 0, scale: 0.97, y: -8 },
  animate: { opacity: 1, scale: 1,    y: 0,  transition: T.comfort },
  exit:    { opacity: 0, scale: 0.97, y: -4, transition: T.quick },
}

export const dialogBackdrop: Variants = {
  initial: { opacity: 0 },
  animate: { opacity: 1, transition: T.quick },
  exit:    { opacity: 0, transition: T.quick },
}

/* ============================================================
 * Drawer / Sheet — slide from edge
 * Usage: mobile menus, side panels
 * ============================================================ */

export const drawer = (side: 'left' | 'right' | 'top' | 'bottom' = 'right'): Variants => {
  const offset = side === 'left' || side === 'top' ? -16 : 16
  const axis = side === 'left' || side === 'right' ? 'x' : 'y'
  return {
    initial: { opacity: 0, [axis]: offset },
    animate: { opacity: 1, [axis]: 0,      transition: T.comfort },
    exit:    { opacity: 0, [axis]: offset / 2, transition: T.quick },
  }
}

/* ============================================================
 * Popover / Dropdown / Tooltip — anchored to trigger
 * ============================================================ */

export const popover: Variants = {
  initial: { opacity: 0, scale: 0.96, y: -4 },
  animate: { opacity: 1, scale: 1,    y: 0, transition: T.standard },
  exit:    { opacity: 0, scale: 0.96, y: -2, transition: T.snap },
}

export const tooltip: Variants = {
  initial: { opacity: 0, scale: 0.92 },
  animate: { opacity: 1, scale: 1, transition: T.quick },
  exit:    { opacity: 0, scale: 0.92, transition: T.snap },
}

/* ============================================================
 * Toast — slides in from bottom-right (Sonner default position)
 * ============================================================ */

export const toast: Variants = {
  initial: { opacity: 0, y: 16, scale: 0.95 },
  animate: { opacity: 1, y: 0,  scale: 1, transition: T.springComfort },
  exit:    { opacity: 0, y: 8,  scale: 0.95, transition: T.quick },
}

/* ============================================================
 * List item — for animated lists with add/remove
 * Best paired with AnimatePresence and `layout` prop on parent
 * ============================================================ */

export const listItem: Variants = {
  initial: { opacity: 0, y: -4, height: 0 },
  animate: { opacity: 1, y: 0, height: 'auto', transition: T.quick },
  exit:    { opacity: 0, y: -2, height: 0,    transition: T.snap },
}

/* ============================================================
 * Button — press feedback (scale down on press)
 * Apply to <motion.button whileTap={buttonPress.whileTap}>
 * ============================================================ */

export const buttonPress = {
  whileTap: { scale: 0.97, transition: T.snap },
  whileHover: { transition: T.snap },
} as const

/* ============================================================
 * Page transition — minimal, for App Router segment transitions
 *
 * USE WITH CAUTION. Most devtool / B2B apps should have NO page
 * transition. Tight density apps feel slower with any animation
 * between routes. Only enable for marketing or consumer-warm
 * presets.
 * ============================================================ */

export const pageTransition: Variants = {
  initial: { opacity: 0 },
  animate: { opacity: 1, transition: T.quick },
  exit:    { opacity: 0, transition: T.snap },
}

/* ============================================================
 * Stagger container — for lists where children should appear
 * sequentially. Use SPARINGLY. Never on marketing scroll-reveal.
 * ============================================================ */

export const staggerContainer: Variants = {
  initial: {},
  animate: {
    transition: {
      staggerChildren: 0.04,     // tight stagger
      delayChildren: 0.04,
    },
  },
}

/* ============================================================
 * Skeleton pulse — alternative to spinner
 * Use as className `animate-skeleton` defined in tokens.css
 * ============================================================ */

export const skeletonPulse = {
  animate: {
    opacity: [0.5, 0.8, 0.5],
    transition: {
      duration: 1.5,
      repeat: Infinity,
      ease: 'easeInOut',
    },
  },
} as const

/* ============================================================
 * Reduced motion — respect user preference
 *
 * If user has prefers-reduced-motion, use these flat variants.
 * Wrap your provider:
 *
 *   import { MotionConfig } from 'motion/react'
 *   <MotionConfig reducedMotion="user">{children}</MotionConfig>
 *
 * Motion will automatically skip transforms; opacity-only animations
 * still play but at the requested duration.
 * ============================================================ */

export const reducedFallback: Variants = {
  initial: { opacity: 0 },
  animate: { opacity: 1, transition: { duration: 0.1 } },
  exit:    { opacity: 0, transition: { duration: 0.1 } },
}

/* ============================================================
 * Forbidden patterns (DO NOT use these)
 *
 * These are commented out as documentation of what NOT to do.
 * If you find yourself reaching for these, reconsider — they are
 * the source of "AI motion taste".
 * ============================================================ */

// ❌ Long fade-in on scroll (commonly auto-generated)
// const SCROLL_REVEAL_BAD: Variants = {
//   initial: { opacity: 0, y: 60 },
//   animate: { opacity: 1, y: 0, transition: { duration: 0.6 } },
// }

// ❌ Heavy spring with bounce (feels childish on B2B / devtool)
// const BOUNCE_BAD: Variants = {
//   initial: { scale: 0 },
//   animate: { scale: 1, transition: { type: 'spring', stiffness: 200, damping: 8 } },
// }

// ❌ Per-letter typewriter animation on hero
// const TYPEWRITER_BAD = '...'  // burns CPU, looks gimmicky on real product
