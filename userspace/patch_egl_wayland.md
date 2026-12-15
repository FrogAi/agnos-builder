# Wayland EGL driver patch

`patch_egl_wayland.py` reproduces `root/usr/lib/aarch64-linux-gnu/libeglSubDriverWayland.so`
from the unmodified library in `debs/agnos-display_0.0.1.deb`, which `e3fce9e` removed from
this repository. It preserves the existing
CommitBuffer null-pointer fix and replaces all four surface flag read/modify/write
sequences with atomic byte updates. Callback and CommitBuffer update bit 0;
SwapBuffers and DequeueBuffer update bit 1. Each update preserves the other bits.

The replacements use AArch64 `LDCLRALB` and `LDSETALB` with nonzero destination
registers for acquire/release semantics. They require LSE atomics
(`HWCAP_ATOMICS`). The instruction slots and intervening instructions stay in
place; the library size, ELF layout, and code outside these patches are unchanged.

From the repository root on Linux, extract the original and regenerate the patch:

```sh
work_dir=$(mktemp -d)
git show e3fce9e^:userspace/debs/agnos-display_0.0.1.deb | git lfs smudge > "$work_dir/agnos-display.deb"
dpkg-deb -R "$work_dir/agnos-display.deb" "$work_dir"
python3 userspace/patch_egl_wayland.py \
  "$work_dir/usr/lib/aarch64-linux-gnu/libeglSubDriverWayland.so" \
  userspace/root/usr/lib/aarch64-linux-gnu/libeglSubDriverWayland.so
```

The helper rejects input whose SHA-256 differs from the known original, checks
each original instruction, and prints the output SHA-256.

| Library | SHA-256 |
| --- | --- |
| Original | `85ddb2f1049f258fb90b1cd62912865d855735cf3ed2bae448a841cd36d8bbcb` |
| Patched | `14d6f4756423faa78a5c71760f889801d26f783b60921df7fdf97d73d19afe0c` |

The helper records each original and replacement instruction word with its
assembly. Replacement encodings were assembled with
`clang --target=aarch64-linux-gnu -march=armv8.1-a` and checked with `llvm-objdump`.
