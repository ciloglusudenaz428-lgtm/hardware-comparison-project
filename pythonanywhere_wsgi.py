# PythonAnywhere > Web sekmesi > WSGI configuration file icerigini bununla degistirin.
# KULLANICIADI kismini kendi PythonAnywhere kullanici adinizla degistirin.
import sys

yol = "/home/KULLANICIADI/donanim-proje/backend"
if yol not in sys.path:
    sys.path.insert(0, yol)

from app import app as application  # noqa
