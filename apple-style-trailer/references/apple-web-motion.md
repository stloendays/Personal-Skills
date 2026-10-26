# Apple web motion, measured

Measured with REA (`rea inspect-web-page` / `analyze-web-bundle`, v6.8.0) on
https://www.apple.com/airpods-pro/ (AirPods Pro 3 page, bundle
`/v/airpods-pro/t/built/scripts/overview/main.built.js`, 2026-10-26).
Values come from the page's own keyframe calls and `overview.built.css`.

## Text entrance (staggered lines)

| Parameter | Value |
|---|---|
| Delay between lines | 0.15 s (`--staggered-delay`) |
| Opacity 0 → 1 | 0.9 s (`--staggered-opacity-duration`) |
| Rise | 30 px → 0 over 0.7 s (`--staggered-translate-y`, `--staggered-translate-y-duration`) |
| Easing | `easeInOutQuad`: `t < .5 ? 2t² : (4 − 2t)t − 1` |
| Blur on text | none on this page; blur appears only as a backdrop on overlays |

## Scroll-pinned section (sticky hardware + two copy blocks)

Section length `--scroll-height: 150vh`. Fractions are of that length,
counted back from the point where the section's bottom leaves the viewport
(negative = after it).

| Event | Window | Motion |
|---|---|---|
| Hardware image | 0.47 → 0.30 | opacity 0 → 1 |
| Copy 1 in | 0.80 → 0.70 | opacity 0 → 1 |
| Copy 1 drift | 0.80 → 0.40 | rise 80 px → 0 (large screens: 50 % → −50 % of its own height), linear, never stops while visible |
| Copy 1 hold | 0.70 → 0.50 | fully opaque |
| Copy 1 out | 0.50 → 0.40 | opacity 1 → 0 |
| Copy 2 in | 0.30 → 0.20 | opacity 0 → 1; rises 100 % of its height (small screens 80 px) → 0 over 0.30 → 0 |
| Copy 2 out | −0.10 → −0.20 | opacity 1 → 0 |

Rhythm: fade 0.1, hold 0.2, fade 0.1, and the copy keeps drifting up through
all of it. As a timeline at 0.1 = 0.4 s: fade in 0.4 s, hold 0.8 s, fade out
0.4 s, with a constant slow rise across the whole 1.6 s.

## Overlays, galleries, parallax

| Element | Values |
|---|---|
| Modal open | 0.8 s `easeInOutCubic`; panel slides 100vh → 0; backdrop alpha and blur ramp from 0 together; dim layer fades in from 25 % of the duration |
| Backdrop blur | `blur(20px)` (14 uses) |
| Gallery slide | holds 6.25 s (other galleries 5 s and 4 s); fade-out reset 0.2 s `easeInQuad`; horizontal scroll `easeInOutQuad` |
| Clip-path reveal | `--clip-path-progress` 1 → 0, starting 70vh before the element, smoothing `ease: 0.3` |
| Image parallax | 30 px → 0 (one case 20 px) over a window that opens 70–100vh before the element |
| Card radius | 28 px; pills 999 px |
| UI transitions | opacity 400 ms ease-in-out; transforms 0.3 s `cubic-bezier(0, 0, 0.5, 1)` |

## Hero video

The hero shows a start-frame JPG, plays `anim/hero/large.mp4`, then rests on an
end-frame JPG. The first and last frames of the clip are exported as stills, so
the page never shows a black or mid-motion frame. The same pattern applies to
our cover rule: the cover image is the clip's first frame.
