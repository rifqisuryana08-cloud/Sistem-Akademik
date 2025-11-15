from hypothesis import given, strategies as st, settings
from core.krs_validators import SKSValidator


@settings(max_examples=1000)
@given(st.lists(st.integers(min_value=1, max_value=4), min_size=0, max_size=50))
def test_total_sks_never_exceeds_limit(sks_list):
    """Property: SKSValidator should pass iff total SKS <= max_sks (default 24).

    We generate random lists of course SKS (1-4) and assert the validator's result
    matches the arithmetic sum condition. Run 1000 examples to get good coverage.
    """
    courses = [{"sks": n} for n in sks_list]
    validator = SKSValidator(max_sks=24)

    result = validator.validate({"selected_courses": courses})
    total = sum(sks_list)

    assert result.passed == (total <= 24), f"total={total}, passed={result.passed}, expected={total <= 24}"
