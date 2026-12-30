"""What the tests share. The tape's built once, in build/, and every test gets a machine of its own."""

import pytest

from chunter import build, model, simulator


@pytest.fixture(scope="package", autouse=True)
def tape():
    """The tape, built from what's here now."""
    return build.build()


@pytest.fixture
def chunter():
    return model.load()


@pytest.fixture
def machine():
    return simulator.Machine()
