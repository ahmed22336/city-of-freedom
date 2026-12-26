// Tells https://ahmed22336.github.io/city-of-freedom/ where the city is running now. Replaces one small file on the "live" branch; no other branch or file is touched.
import { execFile } from 'node:child_process'; import { fileURLToPath } from 'node:url';
export const PAGE = 'https://ahmed22336.github.io/city-of-freedom/'; const cwd = fileURLToPath(new URL('..', import.meta.url));
const git = (args, input) => new Promise((ok, no) => { const c = execFile('git', args, { cwd, timeout: 60000 }, (e, out, err) => e ? no(new Error(err || e.message)) : ok(out.trim())); c.stdin.end(input ?? ''); });
export async function publish(url) { const blob = await git(['hash-object', '-w', '--stdin'], JSON.stringify({ url }) + '\n'), tree = await git(['mktree'], `100644 blob ${blob}\tlink.json\n`), commit = await git(['commit-tree', tree, '-m', 'Current address of the city']); await git(['push', '--force', 'origin', `${commit}:refs/heads/live`]); }
if (process.argv[1] === fileURLToPath(import.meta.url)) { await publish(process.argv[2]); console.log('Published to ' + PAGE); }
