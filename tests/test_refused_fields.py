"""None from nmtc-calc is a refusal with a reason, never zero and never a
dropped row.

nmtc-calc >= 0.3.0 returns net_subsidy, net_subsidy_pct and
interest_savings_to_unwind as None when b_loan_forgiveness_rate or
qalicb_alternative_borrowing_rate was not supplied (neither has a default),
and records the reason in SubsidyResult.refused. The screener supplies
neither, so every screening exercises the None branch; the figure branch is
exercised with a SubsidyResult built from a deal that supplies both.
"""
import dataclasses
import re

import pytest
from click.testing import CliRunner
from nmtccalc import subsidy
from nmtccalc.models.subsidy import REFUSED_ALT_RATE, REFUSED_FORGIVENESS

from nmtc_screener import display
from nmtc_screener.cli import main
from nmtc_screener.screener import run_screening

_ARGS = dict(
    project_name="Maple Street Grocery",
    location="Bronx, NY",
    total_project_cost=8_500_000,
    project_type="retail",
    annual_revenue=3_200_000,
    lic_status="yes",
)
_FLAGS = [
    "--project-name", "Maple Street Grocery", "--location", "Bronx, NY",
    "--total-cost", "8500000", "--project-type", "retail",
    "--annual-revenue", "3200000", "--lic-status", "yes",
]


def _cli_output() -> str:
    # Wide enough that rich does not wrap a refusal reason across lines.
    result = CliRunner().invoke(main, _FLAGS, env={"COLUMNS": "200"}, catch_exceptions=False)
    assert result.exit_code == 0
    return result.output


def _row(output: str, label: str) -> str:
    lines = [ln for ln in output.splitlines() if label in ln]
    assert len(lines) == 1, f"expected one row labelled {label!r}, got {lines}"
    return lines[0]


def test_the_screener_supplies_neither_rate_so_the_figures_are_none():
    sub = run_screening(**_ARGS).subsidy_result
    assert sub.net_subsidy is None
    assert sub.net_subsidy_pct is None
    assert sub.interest_savings_to_unwind is None


def test_summary_states_nmtc_calcs_reason_for_the_missing_net_subsidy():
    summary = run_screening(**_ARGS).plain_english_summary
    assert f'Net subsidy: not computed. nmtc-calc says "{REFUSED_FORGIVENESS}".' in summary


def test_summary_no_longer_asserts_the_b_loan_is_typically_forgiven():
    summary = run_screening(**_ARGS).plain_english_summary
    assert "typically forgiven" not in summary
    assert "not a given" in summary


def test_summary_calls_the_coupon_a_coupon_not_a_cost_of_capital():
    summary = run_screening(**_ARGS).plain_english_summary
    assert "Blended QLICI coupon: 0.35%" in summary
    assert "not a cost of capital" in summary
    assert "Effective blended cost of capital" not in summary


@pytest.mark.parametrize("label, reason", [
    ("Net Subsidy at Unwind", REFUSED_FORGIVENESS),
    ("Net Subsidy as % of Project Cost", REFUSED_FORGIVENESS),
    ("Interest Savings to Unwind", REFUSED_ALT_RATE),
])
def test_report_keeps_each_refused_row_and_prints_its_reason(label, reason):
    row = _row(_cli_output(), label)
    assert reason in row
    assert "$" not in row and "%" not in row.replace("% of Project Cost", ""), row


def test_report_never_renders_a_refused_figure_as_zero():
    out = _cli_output()
    assert not re.search(r"Net Subsidy.*\$0\.00MM", out)
    assert not re.search(r"Net Subsidy as %.*\b0\.0%", out)


def test_report_labels_credits_on_the_statutory_allowance_dates():
    out = _cli_output()
    for t in range(7):
        assert re.search(rf"^\s*t={t}\s", out, re.M), f"missing credit row t={t}"
    assert not re.search(r"^\s*Y1\s", out, re.M)
    assert _row(out, "t=0").split()[1] == "5%"
    assert _row(out, "t=6").split()[1] == "6%"


def test_report_uses_the_renamed_leverage_ratio():
    assert "2.09x" in _row(_cli_output(), "Leverage Loan / Equity")


# --- the figure branch: a deal that supplies both rates ----------------------

def _with_supplied_rates(result):
    from nmtccalc import NMTCDeal
    deal = NMTCDeal(
        project_name=result.project_name,
        total_project_cost=result.total_project_cost,
        nmtc_allocation=result.estimated_allocation,
        credit_price=0.83, leverage_loan_rate=0.055,
        qlici_a_loan_rate=0.005, qlici_b_loan_rate=0.0, cde_fee_rate=0.025,
        b_loan_forgiveness_rate=1.0, qalicb_alternative_borrowing_rate=0.07,
    )
    return dataclasses.replace(result, subsidy_result=subsidy.analyze(deal))


def test_supplied_rates_render_figures_not_reasons(capsys, monkeypatch):
    result = _with_supplied_rates(run_screening(**_ARGS))
    sub = result.subsidy_result
    assert sub.net_subsidy is not None and sub.interest_savings_to_unwind is not None

    monkeypatch.setenv("COLUMNS", "200")
    display.print_subsidy(result)
    out = capsys.readouterr().out
    assert f"${sub.net_subsidy / 1e6:.2f}MM" in _row(out, "Net Subsidy at Unwind")
    assert f"{sub.net_subsidy_pct * 100:.1f}%" in _row(out, "Net Subsidy as % of Project Cost")
    assert f"${sub.interest_savings_to_unwind / 1e6:.2f}MM" in _row(out, "Interest Savings to Unwind")
    assert "REFUSED" not in out


def test_supplied_forgiveness_rate_puts_the_figure_in_the_summary():
    from nmtc_screener.screener import _net_subsidy_sentence
    sub = _with_supplied_rates(run_screening(**_ARGS)).subsidy_result
    sentence = _net_subsidy_sentence(sub)
    assert sentence.startswith(f"Estimated net subsidy at unwind: ${sub.net_subsidy / 1e6:.2f}MM")
    assert f"({sub.net_subsidy_pct * 100:.1f}% of total cost)" in sentence


def test_a_lone_missing_percentage_prints_its_own_reason():
    # nmtc-calc 0.3.0 sets net_subsidy and net_subsidy_pct together; this
    # guards the screener if a later release refuses only the percentage.
    from nmtc_screener.screener import _net_subsidy_sentence
    sub = _with_supplied_rates(run_screening(**_ARGS)).subsidy_result
    sub = dataclasses.replace(
        sub, net_subsidy_pct=None, refused={"net_subsidy_pct": "REFUSED: test reason"}
    )
    assert "(REFUSED: test reason)" in _net_subsidy_sentence(sub)
