"""Every link in the writing goes to a file that's here."""

import re

import pytest

from chunter import paths


@pytest.mark.parametrize("page", ["README.md", "NOTICES.md", "CHANGELOG.md", "CONTRIBUTING.md", "results/README.md"])
def test_links(page):
    path = paths.ROOT / page
    links = re.findall(r"\]\(([^)\s]+)\)", path.read_text())
    here = [link.split("#")[0] for link in links if not re.match(r"[a-z]+:|#", link)]
    assert [link for link in here if not (path.parent / link).exists()] == []
    headings = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in re.findall(r"^#+ (.+)$", path.read_text(), re.M)}
    assert [link for link in links if link.startswith("#") and link[1:] not in headings] == []
