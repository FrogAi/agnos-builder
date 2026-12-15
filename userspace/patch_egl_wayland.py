#!/usr/bin/env python3
import argparse
import hashlib
import struct
from pathlib import Path


ORIGINAL_SHA256 = "85ddb2f1049f258fb90b1cd62912865d855735cf3ed2bae448a841cd36d8bbcb"

# File offsets equal virtual addresses in this library's .text section.
# Each entry is (offset, original instruction, replacement instruction).
PATCHES = [
  # Callback: atomically clear callback-pending bit 0 at surface + 0x78.
  (0x15c84, 0x3941e002, 0x9101e002),  # ldrb w2, [x0, #0x78] -> add x2, x0, #0x78
  (0x15c88, 0x121f7843, 0x52800023),  # and w3, w2, #0xfffffffe -> mov w3, #1
  (0x15c8c, 0x3901e003, 0x38e31044),  # strb w3, [x0, #0x78] -> ldclralb w3, w4, [x2]

  # CommitBuffer: atomically set callback-pending bit 0.
  (0x15fac, 0x3941e26b, 0x9101e26b),  # ldrb w11, [x19, #0x78] -> add x11, x19, #0x78
  (0x15fbc, 0x3200016c, 0x5280002c),  # orr w12, w11, #1 -> mov w12, #1
  (0x15fc0, 0x3901e26c, 0x38ec3169),  # strb w12, [x19, #0x78] -> ldsetalb w12, w9, [x11]

  # Preserve the existing CommitBuffer null-pointer fix.
  (0x16000, 0x14000003, 0xb4000170),  # b 0x1600c -> cbz x16, 0x1602c
  (0x16004, 0xd503201f, 0x14000002),  # nop -> b 0x1600c

  # SwapBuffers: atomically clear buffer-acquired bit 1.
  (0x161ac, 0x3941e260, 0x9101e260),  # ldrb w0, [x19, #0x78] -> add x0, x19, #0x78
  (0x161b8, 0x121e7810, 0x52800050),  # and w16, w0, #0xfffffffd -> mov w16, #2
  (0x161bc, 0x3901e270, 0x38f01001),  # strb w16, [x19, #0x78] -> ldclralb w16, w1, [x0]

  # DequeueBuffer: atomically set buffer-acquired bit 1.
  (0x167e8, 0x3941e295, 0x9101e295),  # ldrb w21, [x20, #0x78] -> add x21, x20, #0x78
  (0x167f0, 0x321f02b6, 0x52800056),  # orr w22, w21, #2 -> mov w22, #2
  (0x167f4, 0x3901e296, 0x38f632a1),  # strb w22, [x20, #0x78] -> ldsetalb w22, w1, [x21]
]


if __name__ == "__main__":
  parser = argparse.ArgumentParser(description="Patch libeglSubDriverWayland.so from agnos-display_0.0.1.deb")
  parser.add_argument("original", type=Path, help="unmodified library extracted from the display package")
  parser.add_argument("output", type=Path, help="destination for the patched library")
  args = parser.parse_args()

  library = bytearray(args.original.read_bytes())
  if hashlib.sha256(library).hexdigest() != ORIGINAL_SHA256:
    parser.error(f"unexpected input SHA-256, expected {ORIGINAL_SHA256}")

  for offset, original, replacement in PATCHES:
    if struct.unpack_from("<I", library, offset)[0] != original:
      parser.error(f"unexpected instruction at 0x{offset:x}, expected 0x{original:08x}")
    struct.pack_into("<I", library, offset, replacement)

  args.output.write_bytes(library)
  print(f"{hashlib.sha256(library).hexdigest()}  {args.output}")
