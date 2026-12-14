from pathlib import Path

from PyInstaller.utils.hooks import collect_dynamic_libs, copy_metadata

packaging = Path(SPECPATH)
project = packaging.parent
data = [
    (str(project / "moru" / "assets"), "moru/assets"),
    (str(project / "examples"), "examples"),
    (str(packaging / "notices"), "notices"),
]
for package in ("langgraph", "langgraph-checkpoint", "langgraph-prebuilt", "langchain-core", "langsmith"):
    data += copy_metadata(package)

analysis = Analysis(
    [str(packaging / "moru_entry.py")],
    pathex=[str(project)],
    binaries=collect_dynamic_libs("vosk") + collect_dynamic_libs("_sounddevice_data"),
    datas=data,
    hiddenimports=["jwt.algorithms", "certifi"],
    excludes=[
        "torch", "chromadb", "sentence_transformers", "transformers", "onnxruntime",
        "numpy", "scipy", "sklearn", "matplotlib", "IPython",
    ],
)
archive = PYZ(analysis.pure)
options = dict(console=False, icon=str(packaging / "Moru.ico"), upx=False, version=str(packaging / "version_info.txt"))
one_file = EXE(archive, analysis.scripts, analysis.binaries, analysis.datas,
               name="Moru-Windows-x64", **options)
portable_exe = EXE(archive, analysis.scripts, exclude_binaries=True, name="Moru", **options)
portable = COLLECT(portable_exe, analysis.binaries, analysis.datas, name="Moru-Windows-x64-Portable", upx=False)

