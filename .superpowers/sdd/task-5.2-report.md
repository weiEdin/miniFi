# Task 5.2: Install and configure Tailwind CSS

## What I implemented

Installed Tailwind CSS v4 with the `@tailwindcss/vite` plugin and configured the frontend build pipeline.

## Changes

- **`web/package.json`** — Added `tailwindcss` and `@tailwindcss/vite` as dev dependencies
- **`web/package-lock.json`** — Updated lockfile
- **`web/vite.config.ts`** — Added `tailwindcss()` plugin and `/api` proxy to backend
- **`web/src/index.css`** — Replaced default Vite styles with `@import "tailwindcss";`

## Verification

- `npm run build` — TypeScript compiles, Vite builds successfully (8.22 kB CSS output)
- `npm run lint` — 0 warnings, 0 errors

## Self-review

All steps from the brief completed exactly as specified. Build output is clean. No `tailwind.config.js` needed with Tailwind v4's Vite plugin approach (the brief listed it as a file to create but no step required it, and v4 uses CSS-first config).
