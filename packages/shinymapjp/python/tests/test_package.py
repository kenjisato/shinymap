import pytest

import shinymapjp

pytestmark = pytest.mark.unit


def test_version_is_a_string():
    assert isinstance(shinymapjp.__version__, str)
