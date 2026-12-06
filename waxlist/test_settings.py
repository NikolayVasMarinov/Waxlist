from .settings import *

STORAGES = STORAGES.copy()
STORAGES["staticfiles"] = {
    "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
}
STORAGES["default"] = {
    "BACKEND": "django.core.files.storage.InMemoryStorage",
}

#Test command: py manage.py test --settings=waxlist.test_settings
