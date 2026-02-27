import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'

export default defineConfig({
  plugins: [vue()],
  base: '/ovpnmanager/',
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src')
    }
  },
  server: {
    origin: 'http://localhost:8010'
  },
  build: {
    outDir: 'ovpnmanager',
    emptyOutDir: true
  }
})
