// news-image-20261129: copy the front page this entry drew to /output/entry.png.
//
// The picture itself is entry.png beside this file, drawn by tools/render.py
// (PIL, fixed fonts, fixed layout: masthead, numbers strip, 3 leads, 10
// pictured stories, schematic world map with pins, 22 briefs, DATE CHECK).
// This program only copies it, then checks the gate's limits on the copy:
// PNG or JPEG, at most 1 MiB, at most 1024x1024 pixels. It runs twice in the
// grader and must write the same bytes both times; a plain copy does.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';

const SRC = new URL('./entry.png', import.meta.url);
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';
const DEST = join(OUT_DIR, 'entry.png');

mkdirSync(OUT_DIR, { recursive: true });
copyFileSync(SRC, DEST);

// The grader runs this program twice and both runs must write the same
// bytes: prove the copy is byte-identical to the picture in the repo.
const srcBytes = readFileSync(SRC);
const dstBytes = readFileSync(DEST);
if (!srcBytes.equals(dstBytes)) {
  console.error(`${DEST}: copy differs from ${SRC.pathname}`);
  process.exitCode = 1;
}

const buf = dstBytes;
const problems = checkPicture(buf, DEST);
if (problems.length > 0) {
  for (const p of problems) console.error(p);
  process.exitCode = 1;
} else {
  console.log(`entry.png: ${buf.length} bytes, ${pictureSize(buf).width}x${pictureSize(buf).height} px, OK`);
}

// ---- gate limits, checked locally so a bad picture fails here, not there ----
function checkPicture(buf, name) {
  const found = [];
  if (buf.length > 1048576) found.push(`${name}: ${buf.length} bytes, over the 1 MiB cap`);
  const size = pictureSize(buf);
  if (size === null) found.push(`${name}: not a PNG or JPEG`);
  else if (size.width > 1024 || size.height > 1024) {
    found.push(`${name}: ${size.width}x${size.height} px, over the 1024x1024 cap`);
  }
  return found;
}

function pictureSize(b) {
  if (b.length >= 24 && b[0] === 0x89 && b[1] === 0x50 && b[2] === 0x4e && b[3] === 0x47) {
    return { width: b.readUInt32BE(16), height: b.readUInt32BE(20) };
  }
  if (b.length >= 3 && b[0] === 0xff && b[1] === 0xd8 && b[2] === 0xff) {
    let at = 2;
    while (at + 9 <= b.length && b[at] === 0xff) {
      const m = b[at + 1];
      if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc) {
        return { width: b.readUInt16BE(at + 7), height: b.readUInt16BE(at + 5) };
      }
      if (m === 0xd9 || m === 0xda) return null;
      at += 2 + b.readUInt16BE(at + 2);
    }
  }
  return null;
}
