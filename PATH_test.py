import cv2
import dlib
import face_recognition
import numpy as np
import pandas as pd
from PIL import Image
import colorama
import pytz
import tzdata
import six
import datetime
import dateutil

from importlib.metadata import version, PackageNotFoundError

def safe_version(pkg_name):
    try:
        return version(pkg_name)
    except PackageNotFoundError:
        return "❌ Not installed"

print("✅ OpenCV version:", cv2.__version__)
print("✅ dlib version:", dlib.__version__)
print("✅ face_recognition loaded from:", face_recognition.__file__)
print("✅ numpy version:", np.__version__)
print("✅ pandas version:", pd.__version__)
print("✅ Pillow (PIL) is working:", Image)
print("✅ colorama version:", safe_version("colorama"))
print("✅ python-dateutil version:", safe_version("python-dateutil"))
print("✅ pytz version:", safe_version("pytz"))
print("✅ tzdata present:", safe_version("tzdata"))
print("✅ six version:", safe_version("six"))
print("✅ click version:", safe_version("click"))

print("🎉 All libraries loaded successfully!")