# Linux development notes

Windows is the primary target. Linux is used for core tests, the Tauri shell and
UI development; real mouse/keyboard automation is replaced by a mock backend.

## Dependencies

Tauri needs WebKitGTK 4.1 development files. On Fedora:

```bash
sudo dnf install webkit2gtk4.1-devel javascriptcoregtk4.1-devel \
  libsoup3-devel librsvg2-devel gtk3-devel
```

On Debian/Ubuntu (package names vary by release):

```bash
sudo apt install libwebkit2gtk-4.1-dev libssl-dev libgtk-3-dev \
  librsvg2-dev patchelf
```

## Commands

```bash
npm install
npm run tauri dev
cargo test -p rew2dsp-core
npm run build
```

## This container

This environment has no root access and only WebKitGTK runtime packages. The
development headers were extracted locally to `/tmp/opencode/tauri-prefix`:

```bash
export PKG_CONFIG_PATH=/tmp/opencode/tauri-prefix/usr/lib64/pkgconfig
```

The prefix contains rewritten `.pc` files and absolute symlinks to the runtime
libraries. This is only a development workaround; do not copy it into release
builds.

## Mock automation

On non-Windows systems `make_backend()` uses `MockBackend`. It records actions
and returns a fixed cursor position, so the UI, plan, worker and calibration
flow can be exercised without touching the real desktop.
