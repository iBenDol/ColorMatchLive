import importlib


def test_required_libraries_importable():
    required_modules = ["PySide6", "cv2"]
    for module in required_modules:
        assert importlib.import_module(module)
