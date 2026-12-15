# Windows 7 x64 portable build (downstream only)

This fork's 11.1.90 build targets x86_64 guests. It includes TCG, HAX (requires a working Intel HAXM driver), SDL2, user networking via libslirp and image utilities. This is a development build, not an official QEMU release. These local compatibility changes are not intended for upstream submission.

Extract the whole ZIP, keeping `share` and the DLLs beside the executables. No installation is needed. From its directory:

```bat
qemu-system-x86_64.exe -version
qemu-system-x86_64.exe -accel tcg -display sdl -nic user -m 512
qemu-img.exe info disk.qcow2
```

The second command opens a VM without a boot disk. Use `-accel hax` only if the driver is available. GTK, WHPX, other guest architectures and zstd are not included. Only use trusted images.

## Rebuild in Git Bash

Use a fresh checkout of this branch, MinGW-w64 GCC 15.2, Python 3.12, Ninja, Git, pkg-config and compatible 64-bit development libraries. The tested environment had GLib 2.86 headers but the Win7 GLib 2.66 runtime, SDL 2.32, pixman, JPEG, PNG and zlib. Set `PKG_CONFIG_PATH` to your dependency prefix. Meson downloads pinned subprojects; the slirp patch is applied after configure. The Python workaround is scoped to this build because some Win7 Python distributions expose a nonfunctional CopyFile2. The normal symlink bundle is not used for this portable build.

```bash
set -e
src=$PWD
export PYTHONPATH="$(cygpath -m "$src/win7/compat")"
export CC=gcc CXX=g++ PKG_CONFIG_PATH=C:/3rd_part/lib/pkgconfig
mkdir build-win7 && cd build-win7
"$src/configure" --target-list=x86_64-softmmu --disable-werror \
  --disable-whpx --enable-hax --disable-gtk --enable-sdl --enable-tools \
  --disable-docs --disable-rust --disable-debug-info --disable-plugins \
  --disable-opengl --disable-curses --disable-gnutls --disable-nettle \
  --disable-gcrypt --disable-capstone --disable-zstd --enable-slirp
pyvenv/bin/meson.exe configure -Ddbus_display=disabled
git -C "$src/subprojects/slirp" apply "$(cygpath -m "$src/win7/slirp.patch")"
ninja -j7 qemu-img.exe qemu-io.exe qemu-nbd.exe qemu-edid.exe \
  storage-daemon/qemu-storage-daemon.exe qga/qemu-ga.exe qemu-system-x86_64.exe
mkdir stage
cp *.exe storage-daemon/*.exe qga/*.exe subprojects/slirp/libslirp-0.dll stage/
cp -r "$src/pc-bios" stage/share
```

Supply matching runtime DLLs alongside the staged files. In particular, use the MinGW `libwinpthread-1.dll` with `clock_gettime64`, Win7-compatible GLib and its dependencies, SDL2, libjpeg-62, libpng16, libzlib and pixman. The release ZIP includes these runtime files. Do not mix DLLs from another QEMU installation. Check `-L help`, `-display help`, `-accel help` and `-netdev help` with the installation isolated from any other QEMU on PATH.
