# -*- mode: python ; coding: utf-8 -*-

import os
from pathlib import Path

spec_dir = Path(os.getcwd())
MCP_JIRA_DIR = spec_dir.parent / 'mcp' / 'jira-mcp-python'

a = Analysis(
    ['run_server.py'],
    pathex=[str(MCP_JIRA_DIR)],
    binaries=[
    ('C:\\Users\\fangx\\AppData\\Roaming\\Python\\Python314\\site-packages\\py_mini_racer\\mini_racer.dll', '.'),
],
    datas=[('app', 'app'), (str(MCP_JIRA_DIR / 'src'), 'src'), (str(MCP_JIRA_DIR / 'config'), 'config')],
    hiddenimports=['app', 'app.api', 'app.models', 'app.services', 'app.tasks', 'app.utils', 'src', 'src.jira_client', 'py_mini_racer'],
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
    name='auto-okr-backend',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
