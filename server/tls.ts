// A self-signed certificate for this computer, made once and kept in data/tls. Browsers only allow the microphone on secure pages, so friends on the same Wi-Fi need https for voice chat.
import { createPrivateKey, generateKeyPairSync, randomBytes, sign, X509Certificate } from 'node:crypto'; import { mkdir, readFile, writeFile } from 'node:fs/promises'; import { join } from 'node:path';
const len = (n: number) => n < 128 ? Buffer.from([n]) : n < 256 ? Buffer.from([0x81, n]) : Buffer.from([0x82, n >> 8, n & 255]);
const der = (tag: number, ...b: Buffer[]) => { const c = Buffer.concat(b); return Buffer.concat([Buffer.from([tag]), len(c.length), c]); };
const seq = (...b: Buffer[]) => der(0x30, ...b), oid = (hex: string) => der(0x06, Buffer.from(hex, 'hex')), octet = (b: Buffer) => der(0x04, b), bool = der(0x01, Buffer.from([255]));
const time = (d: Date) => der(0x18, Buffer.from(d.toISOString().replace(/[-:T]/g, '').slice(0, 14) + 'Z')), bits = (b: Buffer) => der(0x03, Buffer.from([0]), b);
export function selfSigned(ips: string[]) {
  const { privateKey, publicKey } = generateKeyPairSync('ec', { namedCurve: 'prime256v1' }), spki = publicKey.export({ type: 'spki', format: 'der' }), alg = seq(oid('2a8648ce3d040302')), name = seq(der(0x31, seq(oid('550403'), der(0x0c, Buffer.from('City of Freedom'))))), sn = randomBytes(12); sn[0] = sn[0] & 0x7f | 1;
  const san = seq(der(0x82, Buffer.from('localhost')), ...ips.map(i => der(0x87, Buffer.from(i.split('.').map(Number))))), now = Date.now();
  const ext = der(0xa3, seq(seq(oid('551d13'), bool, octet(seq())), seq(oid('551d0f'), bool, octet(der(0x03, Buffer.from([7, 0x80])))), seq(oid('551d25'), octet(seq(oid('2b06010505070301')))), seq(oid('551d11'), octet(san))));
  const tbs = seq(der(0xa0, der(0x02, Buffer.from([2]))), der(0x02, sn), alg, name, seq(time(new Date(now - 864e5)), time(new Date(now + 390 * 864e5))), name, spki, ext);
  const crt = seq(tbs, alg, bits(sign('sha256', tbs, privateKey))); return { key: privateKey.export({ type: 'pkcs8', format: 'pem' }) as string, cert: `-----BEGIN CERTIFICATE-----\n${crt.toString('base64').match(/.{1,64}/g)!.join('\n')}\n-----END CERTIFICATE-----\n` };
}
/** Loads the saved certificate, or makes a new one when it is missing, about to expire, or this computer has a new address. */
export async function certificate(dir: string, ips: string[]) {
  const k = join(dir, 'key.pem'), c = join(dir, 'cert.pem'); try { const key = await readFile(k, 'utf8'), cert = await readFile(c, 'utf8'), x = new X509Certificate(cert); if (Date.parse(x.validTo) - Date.now() > 7 * 864e5 && ips.every(i => x.checkIP(i)) && x.checkPrivateKey(createPrivateKey(key))) return { key, cert }; } catch { /* make one */ }
  const n = selfSigned(ips); await mkdir(dir, { recursive: true }); await writeFile(k, n.key, { mode: 0o600 }); await writeFile(c, n.cert); return n;
}
