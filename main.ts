// Funniest Screenshot On Your Phone — entry program.
//
// Writes one picture to /output/entry.png: a WhatsApp-style phone
// screenshot of a message sent to the wrong group chat ("babe, the pics
// are in your inbox" -> "wrong group. SORRY." -> HR: "We saw them." ->
// "You left the group"). The picture ships in this repository as
// entry.png (576x1024 PNG, 66,122 bytes, under the 1 MiB gate cap) and
// was drawn at build time by render.py in this same repository. The
// program copies it to the required output path, deterministically:
// the same bytes every run.
//
// Node 22, stdlib only. No network, no environment secrets, nothing
// read from outside this repository.

import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const SOURCE = join(HERE, "entry.png");
const OUT_DIR = "/output";
const OUT = join(OUT_DIR, "entry.png");

const bytes = readFileSync(SOURCE);
validatePng(bytes);
mkdirSync(OUT_DIR, { recursive: true });
writeFileSync(OUT, bytes);
console.log(`wrote ${OUT} (${bytes.length} bytes)`);

// Validate the shipped picture before writing it out, so a corrupt or
// wrong-sized asset fails loudly instead of submitting an invalid
// entry. Checks: PNG magic (89 50 4E 47 0D 0A 1A 0A), size at most
// 1 MiB, and dimensions at most 1024x1024 (read from the IHDR chunk).
function validatePng(bytes: Buffer): void {
  const fail = (why: string): never => {
    throw new Error(`entry.png failed validation: ${why}`);
  };
  const PNG_MAGIC = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (bytes.length < 33) fail("too small to be a PNG");
  for (let i = 0; i < PNG_MAGIC.length; i++) {
    if (bytes[i] !== PNG_MAGIC[i]) fail("not a PNG (bad magic bytes)");
  }
  if (bytes.length > 1048576) {
    fail(`too large: ${bytes.length} bytes > 1 MiB`);
  }
  // IHDR is the first chunk: length (4) + "IHDR" (4), then width (4)
  // and height (4), big-endian, starting at offset 16.
  if (bytes.toString("ascii", 12, 16) !== "IHDR") {
    fail("first chunk is not IHDR");
  }
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  if (width > 1024 || height > 1024) {
    fail(`wrong size: ${width}x${height}, gate is at most 1024x1024`);
  }
  // IEND trailer: the last 12 bytes must be length 0 + "IEND" + CRC.
  if (bytes.toString("ascii", bytes.length - 8, bytes.length - 4) !== "IEND") {
    fail("not a whole PNG (missing IEND trailer)");
  }
}
