"""The nmtc-calc surface this package reads, declared once and checked.

nmtc-calc 0.3.0 renamed three result fields this package read and made two
it divided by Optional. 0.1.0 had no record of what it consumed, so the break
surfaced as a TypeError deep inside a summary string. This module is that
record. ``check()`` compares it with the installed nmtc-calc and returns
sentences, not tracebacks; ``require()`` raises them as one
``NmtcCalcContractError`` before any figure is computed.

Keep ``FIELDS_READ`` equal to the attributes the code actually reads:
tests/test_contract.py scans the source and fails if the two drift.
"""
import dataclasses
import typing

# Result class -> every field of it this package reads.
FIELDS_READ = {
    "TransactionResult": frozenset({
        "cde_fee", "investor_equity", "leverage_loan",
        "leverage_loan_to_equity_ratio", "nmtc_coverage", "qei",
        "qlici_a_loan", "qlici_b_loan", "qlici_total", "total_nmtcs",
    }),
    "CreditScheduleResult": frozenset({
        "allowance_years", "annual_credits", "cumulative_credits",
        "pv_credits", "total_nmtcs",
    }),
    "SubsidyResult": frozenset({
        "blended_qlici_coupon", "interest_savings_to_unwind", "net_subsidy",
        "net_subsidy_pct", "refused",
    }),
}

# Fields the code is written to receive as None. A None in any other field
# read above would reach arithmetic, so it must stay non-Optional upstream.
OPTIONAL_HANDLED = {
    "SubsidyResult": frozenset({
        "interest_savings_to_unwind", "net_subsidy", "net_subsidy_pct",
    }),
}

_MODULES = {
    "TransactionResult": "transaction",
    "CreditScheduleResult": "credits",
    "SubsidyResult": "subsidy",
}


class NmtcCalcContractError(RuntimeError):
    """The installed nmtc-calc does not offer the fields this package reads."""


def _is_optional(tp) -> bool:
    return type(None) in typing.get_args(tp)


def _installed_version() -> str:
    try:
        from importlib.metadata import version
        return version("nmtc-calc")
    except Exception:  # pragma: no cover - metadata missing is itself reported
        return "unknown"


def check() -> list:
    """Return one sentence per mismatch between FIELDS_READ and nmtc-calc."""
    from nmtccalc import models

    problems = []
    for cls_name, wanted in FIELDS_READ.items():
        module = getattr(models, _MODULES[cls_name])
        cls = getattr(module, cls_name, None)
        if cls is None or not dataclasses.is_dataclass(cls):
            problems.append(f"nmtccalc.{_MODULES[cls_name]}.{cls_name} is missing or not a dataclass")
            continue
        hints = typing.get_type_hints(cls)
        have = {f.name for f in dataclasses.fields(cls)}
        for name in sorted(wanted - have):
            problems.append(f"{cls_name}.{name} is read by nmtc-screener but the installed nmtc-calc does not have it")
        handled = OPTIONAL_HANDLED.get(cls_name, frozenset())
        for name in sorted(wanted & have):
            if _is_optional(hints.get(name)) and name not in handled:
                problems.append(
                    f"{cls_name}.{name} is Optional in nmtc-calc but nmtc-screener "
                    f"does arithmetic on it without a None branch"
                )
    return problems


def require() -> None:
    """Raise NmtcCalcContractError naming every mismatch, or return None."""
    problems = check()
    if problems:
        raise NmtcCalcContractError(
            f"nmtc-screener cannot use the installed nmtc-calc {_installed_version()}:\n  - "
            + "\n  - ".join(problems)
        )
