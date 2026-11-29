import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  test: {
    // Key derivation and RSA key generation are slow by design, more so on a busy machine.
    testTimeout: 30000,
  },
  server: {
    proxy: {
      '/api': {
        // Forward frontend /api requests to the FastAPI backend running on port 8000
        // Keep the /api prefix so backend routes mounted at /api/* match correctly.
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  }
})
