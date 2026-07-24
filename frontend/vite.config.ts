import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Dev: same-origin proxy → cookies работают без CORS.
// Prod: Nginx сделает то же для /auth, /users, /health.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/auth': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/users': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/health': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/ws': { target: 'ws://127.0.0.1:8000', ws: true },
    },
  },
})
