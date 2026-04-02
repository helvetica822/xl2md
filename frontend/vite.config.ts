import { defineConfig } from 'vitest/config'
import { svelte } from '@sveltejs/vite-plugin-svelte'

// https://vite.dev/config/
export default defineConfig({
  plugins: [svelte({
    compilerOptions: {
      // テスト環境ではHMRを無効にする
      hmr: !process.env.VITEST,
    },
  })],
  resolve: {
    conditions: ['browser'],
  },
  test: {
    // Vitestのテスト設定（Svelte 5 + jsdom）
    environment: 'jsdom',
    globals: true,
    setupFiles: ['./tests/setup.ts'],
  },
  server: {
    proxy: {
      // FlaskバックエンドAPIへのプロキシ設定
      '/api': {
        target: process.env.VITE_API_URL || 'http://localhost:5000',
        changeOrigin: true,
      },
      '/health': {
        target: process.env.VITE_API_URL || 'http://localhost:5000',
        changeOrigin: true,
      },
    },
  },
})
