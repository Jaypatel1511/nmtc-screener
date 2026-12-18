# Changelog

## [0.1.1] — 2026-12-18

### Fixed
- **Crash on every screening under nmtc-calc 0.3.0** (published 2026-09-28).
  0.1.0 declared `nmtc-calc>=0.1.0`, so a fresh `pip install nmtc-screener`
  resolved 0.3.0, whose `SubsidyResult.net_subsidy` and `net_subsidy_pct` are
  Optional; `_generate_summary` divided `None` by a float and raised
  `TypeError`. Behind that error sat three fields 0.3.0 renamed and 0.1.0 still
  read, each an `AttributeError` waiting in the report:
  `effective_cost_of_capital` → `blended_qlici_coupon`,
  `interest_savings_7yr` → `interest_savings_to_unwind`,
  `leverage_ratio` → `leverage_loan_to_equity_ratio`.
- **A `None` is rendered as nmtc-calc's refusal, never as 0 and never by dropping
  the row.** nmtc-calc returns `None` for net subsidy (and its percentage) when
  `b_loan_forgiveness_rate` is not supplied, and for interest savings when
  `qalicb_alternative_borrowing_rate` is not supplied; neither has a default.
  The screener supplies neither, so its report and summary print the reason
  from `SubsidyResult.refused` (e.g. `REFUSED: b_loan_forgiveness_rate not
  supplied (it has no default)`).
- The CLI catches `NmtcCalcContractError`, prints its message to stderr and
  exits 2, with no traceback and no partial report.
- The summary no longer says the B loan "is typically forgiven" (nmtc-calc
  0.3.0 withdrew that claim and quotes the IRS ATG's bona-fide-debt passage), and
  no longer calls the blended QLICI coupon an "effective cost of capital … well
  below conventional market rates".
- The credit schedule is labelled on the statutory allowance dates `t=0`…`t=6`
  (26 U.S.C. §45D(a)(3)), as nmtc-calc 0.3.0 places them, not `Y1`…`Y7`; the
  rate column is derived from the credit, not hard-coded.

### Changed
- **`nmtc-calc>=0.3.0`** (was `>=0.1.0`): the code now reads five fields that
  exist only from 0.3.0 (`blended_qlici_coupon`, `interest_savings_to_unwind`,
  `leverage_loan_to_equity_ratio`, `refused`, `allowance_years`). No upper cap.
- README: removed the unsourced "net subsidy of 15–25% of total project cost"
  and the claim that the report includes a net subsidy; the 7-year period is
  cited to §45D(g)(1), as nmtc-calc states it, not "fixed per Section 45D". The
  sample output is the CLI's own output, regenerated, not edited by hand.

### Added
- `nmtc_screener._contract`: the nmtc-calc fields this package reads, and which
  of them it handles as `None`. `run_screening` checks them first and raises
  `NmtcCalcContractError` naming each missing or newly-Optional field, instead
  of a `TypeError` mid-report. `tests/test_contract.py` checks the installed
  nmtc-calc and checks the declared list against the source.
- CI: Python 3.9–3.14, each against the nmtc-calc floor and the latest release.
- `release.yml`: tag-triggered; version guard (pyproject and `__init__`), wheel
  and sdist each tested from a directory outside the checkout with a
  site-packages origin check, `twine check --strict`, and PyPI Trusted
  Publishing (environment `pypi`). SHA-pinned, node24 actions.
- `MANIFEST.in` so the sdist ships its tests, LICENSE and this file.

### Removed
- `examples/nmtc_feasibility_demo.ipynb`. It was an nmtc-calc 0.2.x demo: it
  passed `compliance_years`, which nmtc-calc 0.3.0 removed, so it crashed on its
  first deal, and it taught what this release withdraws: a net subsidy computed
  without a forgiveness rate, and the blended coupon as an "effective cost of
  capital to the borrower".

## [0.1.0] — 2026-04-29

First release.
