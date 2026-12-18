# nmtc-screener

A Python CLI tool for New Markets Tax Credit (NMTC) feasibility analysis. Answer a few simple questions about your project and receive a complete NMTC screening report — including qualification likelihood, estimated allocation size, capital stack breakdown, a subsidy section, and a plain-English summary. The subsidy section does not report a net subsidy: nmtc-calc refuses to compute one without a B-loan forgiveness rate, and the screener does not assume one (see [Sample Output](#sample-output)).

## What is NMTC?

The New Markets Tax Credit (NMTC) Program incentivizes private investment in low-income communities by providing investors a 39% federal tax credit on Qualified Equity Investments (QEI) over 7 years.

## Installation

```bash
pip install "nmtc-calc>=0.3.0"   # core calculation engine (installed for you)
pip install nmtc-screener    # this tool
```

Or install from source:

```bash
git clone https://github.com/Jaypatel1511/nmtc-screener
cd nmtc-screener
pip install -e ".[dev]"
```

## Usage

### Interactive mode

```bash
nmtc-screener
```

The tool will ask you:

1. **Project name**
2. **Location** (city, state)
3. **Total project cost** ($)
4. **Project type** (manufacturing, healthcare, education, etc.)
5. **Annual revenue** ($)
6. **LIC status** — is the project in a Low Income Community census tract?

### Non-interactive (all flags)

```bash
nmtc-screener \
  --project-name "Detroit Health Clinic" \
  --location "Detroit, MI" \
  --total-cost 12000000 \
  --project-type healthcare \
  --annual-revenue 2000000 \
  --lic-status yes
```

### Available project types

| Key | Label |
|-----|-------|
| `manufacturing` | Manufacturing / Industrial |
| `healthcare` | Healthcare / Medical |
| `education` | Education / Childcare |
| `community` | Community Facility / Nonprofit |
| `mixed_use` | Mixed-Use Development |
| `retail` | Retail / Food Service |
| `office` | Office / Professional Services |
| `other` | Other |

## Sample Output

The non-interactive command above, run with `COLUMNS=120` against nmtc-calc 0.3.0. This is the CLI's output as printed; regenerate it, don't edit it.

```
╭─────────────────────────────────────────────╮
│ NMTC Screener                               │
│ New Markets Tax Credit Feasibility Analysis │
╰─────────────────────────────────────────────╯

Answer a few questions about your project to receive a full NMTC feasibility analysis.


Running NMTC feasibility analysis...


Project: Detroit Health Clinic  |  Location: Detroit, MI

─────────────────────────────────────────────── QUALIFICATION ASSESSMENT ───────────────────────────────────────────────

  Likelihood:  HIGH — STRONG CANDIDATE
  Score:       100/100

  • Project is in a confirmed Low Income Community census tract (+35 pts)
  • Project type 'Healthcare / Medical': Healthcare facilities directly serve underserved LIC residents. (+25 pts)
  • Project cost ≥$10MM — sufficient scale for NMTC transaction economics (+10 pts)
  • Revenue ($2,000,000/yr) covers estimated debt service at 1.25x DSCR (+5 pts)

────────────────────────────────────────────── ESTIMATED NMTC ALLOCATION ───────────────────────────────────────────────

  QEI (NMTC Allocation):  $10.2MM
  Total Tax Credits:      $3.98MM  (39% of QEI over 7 years)

─────────────────────────────────────────────── CAPITAL STACK BREAKDOWN ────────────────────────────────────────────────
                                                                    
  Component                                Amount     % of Project  
 ────────────────────────────────────────────────────────────────── 
  Total Project Cost                     $12.00MM           100.0%  
                                                                    
  NMTC Investment Fund (QEI)             $10.20MM            85.0%  
    Investor Equity                       $3.30MM            27.5%  
    Leverage Loan                         $6.90MM            57.5%  
                                                                    
  QLICI to QALICB                         $9.95MM            82.9%  
    A Loan (Senior)                       $6.90MM            57.5%  
    B Loan (Subordinate)                  $3.05MM            25.4%  
    CDE Fee                               $0.26MM             2.1%  
                                                                    
  Leverage Loan / Equity                    2.09x                   
  NMTC Coverage                             33.1%                   
                                                                    
───────────────────────────────────────────────── NET SUBSIDY ANALYSIS ─────────────────────────────────────────────────
                                                                                                                    
  Net Subsidy at Unwind                          REFUSED: b_loan_forgiveness_rate not supplied (it has no default)  
  Net Subsidy as % of Project Cost               REFUSED: b_loan_forgiveness_rate not supplied (it has no default)  
                                                                                                                    
  Blended QLICI Coupon (not a cost of capital)                                                               0.35%  
  Interest Savings to Unwind                               REFUSED: qalicb_alternative_borrowing_rate not supplied  
                                                                                                                    
──────────────────────────────────────────────── 7-YEAR CREDIT SCHEDULE ────────────────────────────────────────────────
                                                         
   Year     Rate       Annual Credit         Cumulative  
 ─────────────────────────────────────────────────────── 
   t=0       5%             $510,000           $510,000  
   t=1       5%             $510,000         $1,020,000  
   t=2       5%             $510,000         $1,530,000  
   t=3       6%             $612,000         $2,142,000  
   t=4       6%             $612,000         $2,754,000  
   t=5       6%             $612,000         $3,366,000  
   t=6       6%             $612,000         $3,978,000  
                                                         
  Total                   $3,978,000     PV: $3,157,309  
                                                         
──────────────────────────────────────────────── PLAIN-ENGLISH SUMMARY ─────────────────────────────────────────────────
╭──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╮
│                                                                                                                      │
│  Detroit Health Clinic is a Healthcare / Medical project in Detroit, MI with a total cost of $12.0MM.                │
│                                                                                                                      │
│  This project has a HIGH likelihood of qualifying for NMTC financing (screening score: 100/100).                     │
│                                                                                                                      │
│  The estimated NMTC allocation is $10.2MM, generating $3.98MM in federal tax credits over the 7-year compliance      │
│  period.                                                                                                             │
│                                                                                                                      │
│  The capital stack is funded by $3.30MM in tax credit investor equity and a $6.90MM leverage loan, both flowing      │
│  through the NMTC fund.                                                                                              │
│                                                                                                                      │
│  Net subsidy: not computed. nmtc-calc says "REFUSED: b_loan_forgiveness_rate not supplied (it has no default)".      │
│  This screener does not assume the B loan is forgiven: forgiveness is a negotiated exit term, not a given.           │
│                                                                                                                      │
│  Blended QLICI coupon: 0.35% — the principal-weighted average of the A- and B-loan rates, not a cost of capital (it  │
│  ignores every fee).                                                                                                 │
│                                                                                                                      │
│  Recommended next step: Engage a Community Development Entity (CDE) and begin the NMTC allocation application        │
│  process.                                                                                                            │
│                                                                                                                      │
╰──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────╯
```

A `REFUSED:` row is not zero. Since nmtc-calc 0.3.0, B-loan forgiveness and the
QALICB's alternative borrowing rate are inputs with no default: forgiveness is a
negotiated exit term, not a given. The screener supplies neither, so it prints
nmtc-calc's reason in place of the figure rather than assuming one.

## How It Works

NMTC analysis uses industry-standard defaults:

| Parameter | Default | Notes |
|-----------|---------|-------|
| Credit price | $0.83 / $1 of credits | Current market |
| Leverage loan rate | 5.50% | Market rate proxy |
| QLICI A Loan rate | 0.50% | Below-market senior |
| QLICI B Loan rate | 0.00% | Subsidized subordinate |
| CDE fee | 2.50% of QEI | Typical range 2–3% |
| Credit and recapture period | 7 years | Runs from the QEI date to t = 7 (26 U.S.C. §45D(g)(1)) |

The estimated NMTC allocation (QEI) is set to **85% of total project cost**, subject to a $5MM minimum viable deal floor.

Calculations are powered by the [`nmtc-calc`](https://pypi.org/project/nmtc-calc/) library.

## Running Tests

```bash
pytest
pytest --cov=nmtc_screener   # with coverage
```

## License

MIT
