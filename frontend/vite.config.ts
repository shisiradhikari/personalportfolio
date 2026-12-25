import { fileURLToPath } from 'node:url'
import vue from '@vitejs/plugin-vue'
import { defineConfig } from 'vitest/config'

const backend = process.env.BACKEND_URL ?? 'http://127.0.0.1:8000'

export default defineConfig({
  plugins: [vue()],
  resolve: { alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) } },
  // Same-origin in development too, so cookies behave as in production and CORS is not needed.
  server: { proxy: { '/api': backend, '/media': backend } },
  test: { environment: 'jsdom', include: ['tests/**/*.test.ts'] },
})
