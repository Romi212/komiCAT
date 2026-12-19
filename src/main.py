# KomiCAT - manga computer-assisted translation tool
# Copyright (C) 2026 Romi
# SPDX-License-Identifier: AGPL-3.0-or-later

import ctypes
import multiprocessing
import sys
import logging, threading
from data_structure.app_config import AppConfig
from ui.windows.launcher_window import LauncherWindow
from ui.windows.chapter.chapter_window import ChapterWindow
from PyQt6.QtWidgets import QApplication
from PyQt6.QtWidgets import QApplication
from ui import theme
from data_structure import app_config
import sys, traceback, datetime
from pathlib import Path
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QApplication, QMessageBox
from PyQt6.QtCore import QThreadPool, QEventLoop
from PyQt6.QtWidgets import QProgressDialog, QMessageBox
import first_run
from storage.project_storage import ProjectStorage
from storage.resources import get_image_path, IMG_ICON, IMG_PEEK, IMG_ERROR
from storage.process.background_worker import BackgroundWorker   
from ui.controllers.launcher_controller import LauncherController
from errors import KomiError
from ui.windows.error_window import ErrorWindow

LOG_FILE = Path.home() / "komicat_error.log"
logging.basicConfig(
    filename=LOG_FILE, encoding="utf-8", level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("komicat")

def run_setup(app):
    
    if not first_run.needs_setup():
        return True

    dlg = QProgressDialog("Preparing KomiCAT (first run, needs internet)...", None, 0, 0)
    dlg.setWindowTitle("KomiCAT setup")
    dlg.setCancelButton(None)
    dlg.setMinimumDuration(0)
    dlg.show()

    def do_setup():
        first_run.download_models()
        first_run.download_jamdict()
        first_run.download_dictionaries()

    result = {"ok": True, "error": ""}
    loop = QEventLoop()

    worker = BackgroundWorker(do_setup)

    def on_error(msg):
        result["ok"] = False
        result["error"] = msg
        loop.quit()

    worker.signals.finished.connect(lambda _: loop.quit())
    worker.signals.error.connect(on_error)

    QThreadPool.globalInstance().start(worker)
    loop.exec()          # keeps the UI responsive until a signal fires
    dlg.close()

    if not result["ok"]:
        QMessageBox.critical(None, "Setup failed",
            f"Could not download the required files:\n{result['error']}\n\n"
            "Check your connection and restart.")
    return result["ok"]
def as_komi_error(exc):
    """Any exception -> KomiError (KomiErrors pass through unchanged)."""
    if isinstance(exc, KomiError):
        return exc
    err = KomiError(
        f"{type(exc).__name__}: {exc}",
        user_message=f"Something unexpected went wrong.\n({type(exc).__name__}: {exc})",
        solution=f"The details were saved to {LOG_FILE}. Please send me that file.",
    )
    err.__cause__ = exc          # keeps the original in the chain
    return err

_handling = False

def handle_exception(exc_type, exc_value, exc_tb):
    global _handling
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_tb)
        return

    # log the ORIGINAL exception with its real traceback, before converting
    logger.critical("Uncaught exception", exc_info=(exc_type, exc_value, exc_tb))

    if _handling or not QApplication.instance():
        return
    _handling = True
    try:
        ErrorWindow.show_error(None, as_komi_error(exc_value))
    except Exception:
        logger.exception("Failed to show the error dialog")
        QMessageBox.critical(None, "KomiCAT", f"Unexpected error. See {LOG_FILE}")   # last resort
    finally:
        _handling = False



def main():
    sys.excepthook = handle_exception
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Romi.KomiCAT")
    except Exception:
        pass
    app = QApplication(sys.argv)

    if not run_setup(app):
        sys.exit(1)
    first_run.load_config(app_config.config)
    storage = ProjectStorage()
    app.setWindowIcon(QIcon(str(get_image_path(IMG_ICON))))
    app_config.config.load_data(storage.get_config_data())
    theme.theme_manager.set_theme(app_config.config.theme)
    theme.apply(app)                             

    launcher_window = LauncherWindow()
    launcher = LauncherController(launcher_window, storage)   
    launcher_window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    multiprocessing.freeze_support()
    main()
    
