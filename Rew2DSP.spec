# -*- mode: python ; coding: utf-8 -*-
# Build:  pyinstaller Rew2DSP.spec
# Output: dist/Rew2DSP.exe  (onefile, windowed, icon + bundled assets)

a = Analysis(
    ['Rew2DSP.py'],
    pathex=[],
    binaries=[],
    datas=[('assets', 'assets')],          # icons, fonts, logo = --add-data "assets;assets"
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='Rew2DSP',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,                         # = --windowed (no console window)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['assets/Rew2DSP_logo.ico'],      # executable icon
)