import { defineConfig } from 'vite';
const PORT = process.env.GAME_PORT ?? '8787';
export default defineConfig({ server: { port: 5173, proxy: { '/ws': { target: 'ws://localhost:' + PORT, ws: true }, '/tts': 'http://localhost:' + PORT, '/join': 'http://localhost:' + PORT }, fs: { allow: ['..'] } }, build: { outDir: 'dist', chunkSizeWarningLimit: 3000 }, assetsInclude: ['**/*.hdr'] });
