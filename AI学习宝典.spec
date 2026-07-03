# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file for AI 学习宝典
"""

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('chapters.py', '.'),
        ('questions.py', '.'),
        ('questions_extra.py', '.'),
        ('content', 'content'),
    ],
    hiddenimports=[
        'chapters', 'questions', 'questions_extra',
        'content', 'content.ch01', 'content.ch02', 'content.ch03',
        'content.ch04', 'content.ch05', 'content.ch06', 'content.ch07',
        'content.ch08', 'content.ch09', 'content.ch10',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter', 'matplotlib', 'numpy', 'pandas', 'scipy',
        'PIL', 'cv2', 'torch', 'tensorflow', 'sklearn',
        'IPython', 'jupyter', 'notebook',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='AI学习宝典',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # 不显示黑窗口
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
