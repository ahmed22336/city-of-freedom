# City of Freedom (مدينة الحرية)
A 3D multiplayer city for the browser. First playable milestone.

## Run it
1. Install Node 22.18 or newer.
2. `npm install --legacy-peer-deps`
3. `npm run dev`, then open http://localhost:5173

Press O in the game for your party (up to 8): invites, leader, open parties, shared missions, chat, voice and map markers.

For playing with friends: `npm run build`, then `npm start`, then open http://localhost:8787 yourself. The server prints an address such as `https://192.168.x.x:9230`; friends on the same Wi-Fi open that one. It uses a certificate made on your PC (kept in `data/tls`), so their browser shows a warning they accept once. Browsers only allow the microphone on localhost or HTTPS, so voice chat needs that address. If they cannot connect, allow Node.js through the Windows firewall for private networks.

`npm test` runs the rules tests.

## Play from a link, anywhere
`npm run build` once, then `npm run online`. It prints a public `https://….trycloudflare.com` address that anyone can open, with voice chat. It needs [cloudflared](https://github.com/cloudflare/cloudflared/releases), no account. The link works while that window is open and your PC is awake, and it is a new link each time. The permanent link https://ahmed22336.github.io/city-of-freedom/ always opens the running city: at each start, `scripts/live.mjs` pushes the new address to the `live` branch, which that page reads. Your PC runs the city, so your internet upload speed sets how fast others load it. `MAX_PLAYERS` (40) limits how many can join.

## If it is slow
Laptops often run the browser on the built-in graphics chip. In Windows open Settings, System, Display, Graphics, add your browser, choose High performance, and restart it. Settings in the game shows which card is in use.

## Police or criminal
Press K to see both careers. Go on duty at the front desk of Police Headquarters: you get a uniform, a patrol car and calls over the radio, and H arrests a suspect or a wanted player. Zein, beside the covered car on the corniche, sells weapons, gun parts and tools and hands out contracts. With his thermal drill you can open the vault of the Freedom Trust Bank; a party makes the drill faster. If you are caught you go to Delta Prison: work at the benches for a shorter stay, or find a spoon and dig.

## People who answer you
Free conversation uses a small AI model on your own PC. Install [Ollama](https://ollama.com), run `ollama pull qwen3:4b`, and keep Ollama running. Without it, people answer with prepared lines.

## Character voices
Characters speak through Supertonic 3 on the server, offline. They are made in a separate process, so the city never waits for them. The model lives in `server/voices` (383 MB) and comes from huggingface.co/Supertone/supertonic-3 (`onnx/` to `server/voices/onnx`, `voice_styles/` to `server/voices/styles`). Without it the game shows text only. `npm run voices` records new cutscene lines.

## Layout
`shared/` world, catalogue; `server/` simulation, rules, speech, database (`schema.sql`); `client/` 3D client and UI; `tests/`; `tools/` Blender asset scripts.

## Settings
`PORT` (8787), `HTTPS_PORT` (PORT + 443; 0 turns it off), `HOST`, `DATA_DIR`, `DATABASE_URL` for an external PostgreSQL (not tested; the default is an embedded one).
