# Moru Windows bundle notices

Moru uses dynamically loaded Qt and PySide6/shiboken6 6.8.3. The Qt and Qt for Python components are available under their respective open-source licenses. This distribution uses the LGPLv3 option where offered. See GPL-3.0.txt and LGPL-3.0.txt.

- Corresponding Qt 6.8.3 source archive: https://download.qt.io/archive/qt/6.8/6.8.3/single/qt-everywhere-src-6.8.3.tar.xz
- Corresponding Qt for Python (PySide6 and shiboken6) source: https://code.qt.io/cgit/pyside/pyside-setup.git/tag/?h=v6.8.3
- Moru application source and PyInstaller packaging inputs: https://github.com/breadhun0814/moru-desktop-pet
- PyInstaller 6.22.3 source and bootloader exception: https://github.com/pyinstaller/pyinstaller/tree/v6.22.3
- Filename similarity uses multilingual E5 small, including the Xenova ONNX conversion. [Model and license](https://huggingface.co/intfloat/multilingual-e5-small) · [ONNX conversion](https://huggingface.co/Xenova/multilingual-e5-small) · [MIT license](E5-MIT.txt)

The portable ZIP has a replaceable _internal/PySide6 directory and separate shared libraries. Unpack it before running Moru.exe. The standalone download can be rebuilt from the published Moru source and packaging inputs using a compatible replacement Qt/PySide6 build. You may replace or debug modifications to the LGPL libraries.

