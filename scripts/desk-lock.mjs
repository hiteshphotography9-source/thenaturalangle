#!/usr/bin/env node
// Studio Desk is stored in this public repo only as an encrypted page.
//   DESK_PASS=... node scripts/desk-lock.mjs unlock out.html   -> readable copy (keep it OUTSIDE the repo)
//   DESK_PASS=... node scripts/desk-lock.mjs lock   in.html    -> writes desk-ce04eee564d7/index.html
// Never commit the readable copy or the password.
import { webcrypto as wc } from 'node:crypto';
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
const PAGE = fileURLToPath(new URL('../desk-ce04eee564d7/index.html', import.meta.url));
const SHELL = fileURLToPath(new URL('./desk-lock.shell.html', import.meta.url));
const ITER = 600000, b64 = u => Buffer.from(u).toString('base64'), un = s => new Uint8Array(Buffer.from(s, 'base64'));
const [, , cmd, file] = process.argv, pass = process.env.DESK_PASS;
if (!pass || pass.length < 12 || !file || !['lock', 'unlock'].includes(cmd)) { console.error('Use: DESK_PASS=(12+ characters) desk-lock.mjs lock|unlock <file>'); process.exit(1); }
const old = existsSync(PAGE) && readFileSync(PAGE, 'utf8').match(/id="box" type="application\/json">([^<]+)</);
const box = old && JSON.parse(old[1]);
const key = async salt => wc.subtle.deriveKey({ name: 'PBKDF2', hash: 'SHA-256', iterations: ITER, salt }, await wc.subtle.importKey('raw', new TextEncoder().encode(pass.normalize('NFC')), 'PBKDF2', false, ['deriveKey']), { name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt']);
const open = async () => new TextDecoder().decode(await wc.subtle.decrypt({ name: 'AES-GCM', iv: un(box.iv) }, await key(un(box.salt)), un(box.data)));
if (cmd === 'unlock') { if (!box) throw new Error('Page is not locked'); writeFileSync(file, await open(), { mode: 0o600 }); console.log('Readable copy written to', file); }
else {
  // same password keeps the same salt, so devices that are already unlocked stay unlocked
  let salt = wc.getRandomValues(new Uint8Array(16));
  if (box) { try { await open(); salt = un(box.salt); } catch { console.log('New password: every device will ask for it once.'); } }
  const iv = wc.getRandomValues(new Uint8Array(12)), src = readFileSync(file, 'utf8');
  if (!src.includes('<title>TNA Studio Desk</title>') || src.includes('id="box"')) throw new Error('This is not the readable Studio Desk page');
  const data = new Uint8Array(await wc.subtle.encrypt({ name: 'AES-GCM', iv }, await key(salt), new TextEncoder().encode(src)));
  writeFileSync(PAGE, readFileSync(SHELL, 'utf8').replace('__BOX__', () => JSON.stringify({ iter: ITER, salt: b64(salt), iv: b64(iv), data: b64(data) })));
  console.log('Locked page written,', data.length, 'bytes');
}
