"""Contract with nmtc-calc: the fields this package reads must exist, and any
that are Optional must be ones the code renders a None for.

nmtc-calc 0.3.0 renamed three fields nmtc-screener 0.1.0 read and made two of
them Optional; 0.1.0 crashed with a TypeError in _generate_summary. These tests
fail with a sentence naming the field instead.
"""
import dataclasses
import pathlib
import re
from typing import Optional

import pytest

import nmtc_screener
from nmtc_screener import _contract
from nmtc_screener._contract import FIELDS_READ, NmtcCalcContractError
from nmtc_screener.screener import run_screening

_PKG = pathlib.Path(nmtc_screener.__file__).parent

_ARGS = dict(
    project_name="Contract Check",
    location="Bronx, NY",
    total_project_cost=8_500_000,
    project_type="retail",
    annual_revenue=3_200_000,
    lic_status="yes",
)


def test_installed_nmtc_calc_offers_every_field_read():
    problems = _contract.check()
    if problems:
        pytest.fail(
            "the installed nmtc-calc breaks nmtc-screener's contract:\n  - "
            + "\n  - ".join(problems),
            pytrace=False,
        )


def _fields_read_in_source() -> dict:
    """Every nmtc-calc result attribute the package source reads."""
    aliases = {
        "TransactionResult": r"(?:tx|transaction_result)",
        "CreditScheduleResult": r"(?:cr|credit_result)",
        "SubsidyResult": r"(?:sub|subsidy_result)",
    }
    found = {k: set() for k in aliases}
    for path in _PKG.glob("*.py"):
        if path.name == "_contract.py":
            continue
        src = path.read_text(encoding="utf-8")
        for cls, alias in aliases.items():
            found[cls] |= set(re.findall(rf"\b{alias}\.([a-z_][a-z0-9_]*)", src))
        # Fields named as strings: money_or_refused("net_subsidy"), refused_reason(sub, "x")
        found["SubsidyResult"] |= set(re.findall(r'_or_refused\("([a-z_0-9]+)"\)', src))
        found["SubsidyResult"] |= set(re.findall(r'refused_reason\(sub, ["\']([a-z_0-9]+)', src))
    found["SubsidyResult"].discard("get")  # sub.refused.get
    return found


def test_declared_fields_equal_the_fields_the_source_reads():
    in_source = _fields_read_in_source()
    for cls, declared in FIELDS_READ.items():
        assert in_source[cls] == set(declared), (
            f"{cls}: _contract.FIELDS_READ is out of step with the source. "
            f"Read but undeclared: {sorted(in_source[cls] - declared)}; "
            f"declared but unread: {sorted(declared - in_source[cls])}"
        )


@pytest.fixture
def broken_subsidy_result(monkeypatch):
    """A SubsidyResult shaped like a future nmtc-calc that renames one field
    and makes another Optional that the screener does arithmetic on."""
    from nmtccalc.models import subsidy

    @dataclasses.dataclass
    class SubsidyResult:
        net_subsidy: Optional[float]
        net_subsidy_pct: Optional[float]
        interest_savings_to_unwind: Optional[float]
        blended_qlici_coupon_renamed: float
        refused: Optional[dict]

    monkeypatch.setattr(subsidy, "SubsidyResult", SubsidyResult)


def test_check_names_a_missing_field_and_an_unhandled_optional(broken_subsidy_result):
    problems = _contract.check()
    assert (
        "SubsidyResult.blended_qlici_coupon is read by nmtc-screener but "
        "the installed nmtc-calc does not have it"
    ) in problems
    assert (
        "SubsidyResult.refused is Optional in nmtc-calc but nmtc-screener does "
        "arithmetic on it without a None branch"
    ) in problems
    assert len(problems) == 2


def test_run_screening_refuses_with_a_message_not_a_type_error(broken_subsidy_result):
    with pytest.raises(NmtcCalcContractError) as exc:
        run_screening(**_ARGS)
    msg = str(exc.value)
    assert msg.startswith("nmtc-screener cannot use the installed nmtc-calc ")
    assert "SubsidyResult.blended_qlici_coupon" in msg
    assert "SubsidyResult.refused is Optional" in msg


def test_cli_prints_the_contract_message_and_exits_nonzero_without_traceback(
    broken_subsidy_result,
):
    from click.testing import CliRunner

    from nmtc_screener.cli import main

    flags = [
        "--project-name", _ARGS["project_name"],
        "--location", _ARGS["location"],
        "--total-cost", str(_ARGS["total_project_cost"]),
        "--project-type", _ARGS["project_type"],
        "--annual-revenue", str(_ARGS["annual_revenue"]),
        "--lic-status", _ARGS["lic_status"],
    ]
    # catch_exceptions=False: an uncaught NmtcCalcContractError fails this test
    # with its traceback, which is the behaviour being ruled out.
    result = CliRunner().invoke(main, flags, catch_exceptions=False)
    assert result.exit_code == 2, result.output
    assert "nmtc-screener cannot use the installed nmtc-calc " in result.output
    assert "SubsidyResult.blended_qlici_coupon" in result.output
    assert "Traceback" not in result.output
    assert "QUALIFICATION ASSESSMENT" not in result.output  # no partial report
