from pathlib import Path

from PyInstaller.utils.hooks import copy_metadata

root = Path(SPECPATH)
icon = root / "assets" / "MandoMeter.ico"

analysis = Analysis(
    [str(root / "run_tray.pyw")],
    pathex=[str(root)],
    datas=[(str(icon), "assets"), *copy_metadata("httpx2")],
    hiddenimports=["anyio._backends._asyncio"],
)

# Keep only the Qt features used by this Windows tray application.
# Explicit exclusions, not a broad wildcard: review again when Qt changes.
# Preserve qwindows (platform), qico (application icon), and the native style.
# TLS is handled by Python/httpx2, not Qt. No SVG, touch or OpenGL rendering
# is used by MandoMeter's QWidget/QPainter interface.
_qt_optional_binaries = {
    "pyside6/qt6network.dll",
    "pyside6/qtnetwork.pyd",
    "pyside6/qt6svg.dll",
    "pyside6/opengl32sw.dll",
    "pyside6/plugins/generic/qtuiotouchplugin.dll",
    "pyside6/plugins/iconengines/qsvgicon.dll",
    "pyside6/plugins/imageformats/qgif.dll",
    "pyside6/plugins/imageformats/qicns.dll",
    "pyside6/plugins/imageformats/qjpeg.dll",
    "pyside6/plugins/imageformats/qsvg.dll",
    "pyside6/plugins/imageformats/qtga.dll",
    "pyside6/plugins/imageformats/qtiff.dll",
    "pyside6/plugins/imageformats/qwbmp.dll",
    "pyside6/plugins/imageformats/qwebp.dll",
    "pyside6/plugins/networkinformation/qnetworklistmanager.dll",
    "pyside6/plugins/platforms/qdirect2d.dll",
    "pyside6/plugins/platforms/qminimal.dll",
    "pyside6/plugins/platforms/qoffscreen.dll",
    "pyside6/plugins/tls/qcertonlybackend.dll",
    "pyside6/plugins/tls/qopensslbackend.dll",
    "pyside6/plugins/tls/qschannelbackend.dll",
}
def _normalized(name):
    return name.replace("\\", "/").lower()

# PyInstaller may place extension modules in binaries; also inspect datas.
# Never remove similarly named non-Qt files, especially Python's TLS DLLs.
removed = []
def _prune(toc):
    kept = []
    for entry in toc:
        if _normalized(entry[0]) in _qt_optional_binaries:
            removed.append(entry[0])
        else:
            kept.append(entry)
    return kept

analysis.binaries = _prune(analysis.binaries)
analysis.datas = _prune(analysis.datas)

# MandoMeter uses its own Japanese/English strings, not Qt translation catalogs.
# Experiment: exclude only .qm files directly under PySide6/translations/.
removed_translations = []
def _prune_translations(toc):
    kept = []
    for entry in toc:
        name = _normalized(entry[0])
        if name.startswith('pyside6/translations/') and name.endswith('.qm') and name.count('/') == 2:
            removed_translations.append(entry[0])
        else:
            kept.append(entry)
    return kept

analysis.binaries = _prune_translations(analysis.binaries)
analysis.datas = _prune_translations(analysis.datas)
print(f'MandoMeter Qt translation pruning: removed {len(removed_translations)} entries: {sorted(removed_translations)}')

_required = {
    "pyside6/qt6core.dll", "pyside6/qt6gui.dll", "pyside6/qt6widgets.dll",
    "pyside6/qtcore.pyd", "pyside6/qtgui.pyd", "pyside6/qtwidgets.pyd",
    "pyside6/plugins/platforms/qwindows.dll",
    "pyside6/plugins/imageformats/qico.dll",
    "pyside6/plugins/styles/qmodernwindowsstyle.dll",
    "shiboken6/shiboken6.abi3.dll",
}
_present = {_normalized(entry[0]) for entry in analysis.binaries + analysis.datas}
if _required - _present:
    raise RuntimeError(f"Missing required Qt binaries: {sorted(_required - _present)}")
print(f"MandoMeter Qt pruning: removed {len(removed)} entries: {sorted(removed)}")

pyz = PYZ(analysis.pure)
exe = EXE(
    pyz,
    analysis.scripts,
    analysis.binaries,
    analysis.datas,
    name="MandoMeter",
    icon=str(icon),
    console=False,
    uac_admin=False,
    upx=False,
)
