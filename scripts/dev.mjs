// Runs the game server and the Vite client together.
import { spawn } from 'node:child_process'; import { createServer } from 'vite';
const s = spawn(process.execPath, ['--watch-path=server', '--watch-path=shared', 'server/index.ts'], { stdio: 'inherit', env: { ...process.env, PORT: process.env.GAME_PORT ?? '8787' } }); const v = await createServer({ configFile: 'client/vite.config.ts', root: 'client' }); await v.listen(); v.printUrls(); const stop = () => { s.kill(); v.close().then(() => process.exit(0)); }; process.on('SIGINT', stop); process.on('SIGTERM', stop);
