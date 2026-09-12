import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

const dir = path.dirname(fileURLToPath(import.meta.url))
const workspace = path.resolve(dir, '../..')
const siteSrc = path.resolve(workspace, 'TheSystemSite/src')

export default defineConfig({
  plugins: [react(), tailwindcss()],
  resolve: {
    alias: {
      '@site': siteSrc,
      react: path.resolve(dir, 'node_modules/react'),
      'react-dom': path.resolve(dir, 'node_modules/react-dom'),
      'react-router-dom': path.resolve(dir, 'node_modules/react-router-dom'),
      'lucide-react': path.resolve(dir, 'node_modules/lucide-react'),
      aos: path.resolve(dir, 'node_modules/aos'),
      recharts: path.resolve(dir, 'node_modules/recharts'),
    },
    dedupe: ['react', 'react-dom', 'react-router-dom'],
  },
  server: {
    port: 5174,
    fs: {
      allow: [workspace],
    },
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
        ws: true,
      },
    },
  },
  optimizeDeps: {
    include: ['aos'],
  },
  build: {
    rollupOptions: {
      input: {
        main: path.resolve(dir, 'index.html'),
        preview: path.resolve(dir, 'preview.html'),
      },
    },
  },
})
