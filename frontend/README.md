# Frontend

Vite + React + TypeScript SPA for Ganbaru Work Space.

## Dev

1. Start `main_panel` (Docker or locally on `:8000`).
2. From this folder:

```bash
npm install
npm run dev
```

Open http://localhost:5173 — Vite proxies `/auth`, `/users`, `/health` to the API so httpOnly cookies work.

## Build

```bash
npm run build
```

Static files land in `dist/` (Nginx will serve them later).
