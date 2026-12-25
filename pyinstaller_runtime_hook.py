"""Prepare frozen Qt libraries and the verified HTTPS trust bundle."""

import os
import sys
from pathlib import Path
from ids_tls import configure_frozen_ca


qt_bin = Path(sys._MEIPASS) / "PyQt6" / "Qt6" / "bin"
if qt_bin.is_dir():
    os.environ["PATH"] = f"{qt_bin}{os.pathsep}{os.environ.get('PATH', '')}"
    if hasattr(os, "add_dll_directory"):
        os.add_dll_directory(str(qt_bin))

# curl_cffi caches its CA path on import; configure it before yt-dlp loads.
configure_frozen_ca(Path(sys._MEIPASS) / "certifi" / "cacert.pem",
                    Path(os.environ["LOCALAPPDATA"]) / "I-DS" / "trust")
