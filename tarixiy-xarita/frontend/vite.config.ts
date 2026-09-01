import { fileURLToPath, URL } from 'node:url';
import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';

// Backend `/api` va `/media` manzillarini dev serverda proksi qilamiz —
// shu tufayli frontend kodida hech qanday absolyut manzil yozilmaydi.
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) },
  },
  server: {
    port: 5173,
    proxy: {
      '/api': { target: 'http://127.0.0.1:8000', changeOrigin: true },
      '/media': { target: 'http://127.0.0.1:8000', changeOrigin: true },
    },
  },
  build: {
    outDir: 'dist',
    sourcemap: false,
    rollupOptions: {
      output: {
        manualChunks: {
          // Xarita kutubxonasi alohida chunk — admin sahifalarida yuklanmaydi.
          geo: ['d3-geo', 'topojson-client'],
        },
      },
    },
  },
  test: {
    environment: 'jsdom',
    globals: true,
  },
});
