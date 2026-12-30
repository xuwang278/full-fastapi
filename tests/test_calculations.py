# name of the file needs to be prefixed with test_ for pytest to discover it
from app.calculations import add, subtract, multiply, divide


# name of the function needs to be prefixed with test_ for pytest to discover it
def test_add():
    assert add(1, 2) == 3


def test_subtract():
    assert subtract(3, 2) == 1


def test_multiply():
    assert multiply(3, 2) == 6


def test_divide():
    assert divide(6, 2) == 3.0
