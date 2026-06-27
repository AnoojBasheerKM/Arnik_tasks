import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Let React handle page URLs; only proxy API calls (JSON) to Django
function djangoProxy() {
  return {
    target: 'http://127.0.0.1:8000',
    changeOrigin: true,
    bypass(req) {
      if (req.method === 'GET' && req.headers.accept?.includes('text/html')) {
        return '/index.html'
      }
    },
  }
}

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/auth': djangoProxy(),
      '/superadmin': djangoProxy(),
      '/plans': djangoProxy(),
      '/users': djangoProxy(),
      '/subscriptions': djangoProxy(),
      '/billing': djangoProxy(),
      '/dashboard': djangoProxy(),
    },
  },
})
