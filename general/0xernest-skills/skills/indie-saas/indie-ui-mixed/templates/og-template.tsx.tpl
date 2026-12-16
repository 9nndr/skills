/**
 * app/opengraph-image.tsx — dynamic OG image
 * Generated from .design-system.md by indie-ui-mixed skill on {DATE}
 *
 * Renders at 1200x630 using @vercel/og + satori. Pulls fonts and
 * brand color from .design-system.md tokens. Auto-discovered by
 * Next.js App Router metadata convention — no manual <meta> needed.
 *
 * Setup:
 *   1. Place this file at `app/opengraph-image.tsx`
 *   2. (Optional) Place per-route variants at `app/<route>/opengraph-image.tsx`
 *   3. Download a font binary and place at `app/<font-name>.ttf`
 *      (Geist: https://github.com/vercel/geist-font/releases)
 *
 * Verify:
 *   curl https://yourdomain.com/opengraph-image | open -f -a Preview
 *
 * Or use Vercel's OG playground while developing:
 *   https://og-playground.vercel.app
 */

import { ImageResponse } from 'next/og'

// ============================================================
// Image metadata (Next.js metadata convention)
// ============================================================
export const alt = '{PRODUCT_NAME} — {ONE_LINE_VALUE_PROP}'
export const size = { width: 1200, height: 630 }
export const contentType = 'image/png'

// ============================================================
// Font loading
// Replace `Geist-Bold.ttf` with your display font from .design-system.md
// ============================================================
async function loadFont() {
  const fontData = await fetch(
    new URL('./Geist-Bold.ttf', import.meta.url)
  ).then((res) => res.arrayBuffer())
  return fontData
}

// ============================================================
// Brand tokens — replace with actual values from .design-system.md
// ============================================================
const BRAND = {
  background: '{LIGHT_BG_HEX}',         // convert oklch to hex for OG render
  foreground: '{LIGHT_FG_HEX}',
  muted_foreground: '{LIGHT_MUTED_FG_HEX}',
  accent: '{ACCENT_HEX}',
  border: '{LIGHT_BORDER_HEX}',
} as const

// ============================================================
// Image route
// ============================================================
export default async function OpengraphImage() {
  const font = await loadFont()

  return new ImageResponse(
    (
      <div
        style={{
          display: 'flex',
          flexDirection: 'column',
          width: '100%',
          height: '100%',
          background: BRAND.background,
          color: BRAND.foreground,
          fontFamily: '"Display"',
          padding: '64px',
          position: 'relative',
        }}
      >
        {/* Top row — small product name + accent dot */}
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '12px',
            fontSize: '22px',
            color: BRAND.muted_foreground,
            letterSpacing: '0.02em',
            textTransform: 'uppercase',
          }}
        >
          <div
            style={{
              width: 10,
              height: 10,
              borderRadius: 9999,
              background: BRAND.accent,
            }}
          />
          {'{PRODUCT_NAME}'}
        </div>

        {/* Main headline — the most-seen surface of your product */}
        <div
          style={{
            display: 'flex',
            flexGrow: 1,
            alignItems: 'center',
            fontSize: '88px',
            fontWeight: 600,
            lineHeight: 1.05,
            letterSpacing: '-0.03em',
            maxWidth: '900px',
            marginTop: '32px',
          }}
        >
          {/* Replace with one specific value prop, not generic */}
          {'{HEADLINE_OR_PAGE_TITLE}'}
        </div>

        {/* Bottom row — proof line + domain */}
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'baseline',
            fontSize: '24px',
            color: BRAND.muted_foreground,
            borderTop: `1px solid ${BRAND.border}`,
            paddingTop: '24px',
          }}
        >
          <span>{'{ONE_LINE_PROOF}'}</span>
          <span style={{ color: BRAND.foreground, fontWeight: 600 }}>
            {'{YOUR_DOMAIN}'}
          </span>
        </div>
      </div>
    ),
    {
      ...size,
      fonts: [
        {
          name: 'Display',
          data: font,
          style: 'normal',
          weight: 600,
        },
      ],
    }
  )
}
