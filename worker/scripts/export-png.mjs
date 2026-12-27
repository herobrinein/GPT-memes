// Use the same canvas and margins as the production stickers. Keep the source intact.
import sharp from 'sharp';
import { resolve } from 'node:path';
import { writeFile } from 'node:fs/promises';
import { createHash } from 'node:crypto';

const [src, dest] = process.argv.slice(2);
if (!src || !dest || resolve(src) === resolve(dest) || !dest.endsWith('.png')) {
  throw new Error('Usage: node scripts/export-png.mjs transparent-original.png new-sticker.png');
}
if (!(await sharp(src).metadata()).hasAlpha) throw new Error('Expected a transparent original');
const bytes = await sharp(src)
  .resize(352, 352, {fit:'contain', background:'#00000000'})
  .extend({top:16, right:16, bottom:16, left:16, background:'#00000000'})
  .png({compressionLevel:9}).toBuffer();
if (bytes.length > 449980) throw new Error('PNG too large for the widget');
await writeFile(dest, bytes, {flag:'wx'});
console.log(createHash('sha256').update(bytes).digest('hex'), dest);
