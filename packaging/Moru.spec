import os
from pathlib import Path

from PyInstaller.utils.hooks import collect_dynamic_libs, copy_metadata, collect_submodules

packaging = Path(SPECPATH)
project = packaging.parent
data = [
    (str(project / "moru" / "assets"), "moru/assets"),
    (str(project / "examples"), "examples"),
    (str(packaging / "notices"), "notices"),
]
for package in ("langgraph", "langgraph-checkpoint", "langgraph-prebuilt", "langchain-core", "langsmith"):
    data += copy_metadata(package)
data += copy_metadata("supertonic", recursive=True)
model_dir = os.environ.get("MORU_BUNDLE_NATURAL_VOICE")
if model_dir:
    data.append((model_dir, "moru/assets/voice/supertonic-3-ko"))
filename_model = project / ".models" / "filename-e5"
if all((filename_model / filename).is_file() for filename in ("model.onnx", "tokenizer.json")):
    data.append((str(filename_model), "moru/assets/search/filename-e5"))

analysis = Analysis(
    [str(packaging / "moru_entry.py")],
    pathex=[str(project)],
    binaries=collect_dynamic_libs("vosk") + collect_dynamic_libs("_sounddevice_data") + collect_dynamic_libs("onnxruntime"),
    datas=data,
    hiddenimports=["jwt.algorithms", "certifi"] + collect_submodules("winrt"),
    excludes=[
        "torch", "chromadb", "sentence_transformers", "transformers",
        "scipy", "sklearn", "matplotlib", "IPython",
    ],
)
archive = PYZ(analysis.pure)
options = dict(console=False, icon=str(packaging / "Moru.ico"), upx=False, version=str(packaging / "version_info.txt"))
one_file = EXE(archive, analysis.scripts, analysis.binaries, analysis.datas,
               name="Moru-Windows-x64", **options)
portable_exe = EXE(archive, analysis.scripts, exclude_binaries=True, name="Moru", **options)
portable = COLLECT(portable_exe, analysis.binaries, analysis.datas, name="Moru-Windows-x64-Portable", upx=False)

