"""The Spectrum has to say exactly what Python says, piece for piece, with the same it nearly said and the same numbers."""

import pytest

from chunter.compare import SIXTEEN, compare, sixty_four


@pytest.mark.parametrize("go", SIXTEEN, ids=lambda go: f"{go[0] or 'nothing'}-{go[1]}-{go[2]}")
def test_sixteen_goes(go):
    same, different = compare([go])
    assert different == []
    assert same > 0


@pytest.mark.slow
@pytest.mark.parametrize("some", range(8))
def test_sixty_four_more(some):
    same, different = compare(sixty_four()[some::8])
    assert different == []
    assert same > 0
