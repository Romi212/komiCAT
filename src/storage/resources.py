
import os
import json, re, shutil
from PyQt6.QtCore import QStandardPaths
from pathlib import Path
import sys
from PIL import Image

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif"}

DATA_DIR = Path(QStandardPaths.writableLocation(
    QStandardPaths.StandardLocation.AppDataLocation))
IMAGES_DIR = "resources/images/"
FONT_DIR = "resources/fonts/"
DICT_DIR = "resources/dicts/"

IMG_ICON = "icon/komi-chan.png"
IMG_PEEK = "komi-peek.png"
IMG_ERROR = "komi-error.png"
IMG_LOAD = "komi-load.gif"
IMG_LOGO = "icon/logo-horizontal-byn.png"

APP_FONT = "Zen Kaku Gothic Antique"
def resource(rel):
        base = getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent)
        return Path(base) / rel
    
def get_image_path(rel):
        return resource(IMAGES_DIR+rel)

def get_dictionary(language):
        return resource(DICT_DIR + language)