import pytest
from pydantic import ValidationError

from packages.domain.models import DomainValue


def test_observed_requires_source_ref():
    with pytest.raises(ValidationError):
        DomainValue(semantic_status="observed", value="MBRX")


def test_inferred_requires_assumptions():
    with pytest.raises(ValidationError):
        DomainValue(semantic_status="inferred", value=0.42)


def test_missing_is_allowed():
    value = DomainValue(semantic_status="missing", value=None)
    assert value.value is None
