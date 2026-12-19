import {defineConfig} from 'vite'
export default defineConfig({server:{proxy:{'/api':{target:'http://127.0.0.1:8000',changeOrigin:false}}},build:{rollupOptions:{output:{manualChunks:{react:['react','react-dom'],math:['katex']}}}}})
