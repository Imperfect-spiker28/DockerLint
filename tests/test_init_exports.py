import importlib


def test_init_has_version() -> None:
    if 'dockerlint':
        mod = importlib.import_module('dockerlint')
        assert hasattr(mod, '__version__')
