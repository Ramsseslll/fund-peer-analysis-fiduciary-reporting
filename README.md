# Fund Peer Analysis & Fiduciary Reporting

## Quick start — GUI and terminal

**Local interactive dashboard** (Python 3.11+ recommended):

```bash
python -m pip install -r requirements-gui.txt -r requirements-charts.txt
python gui_app.py
```

The interface opens in your browser at `http://127.0.0.1:7860`. Select **Run analysis**, then inspect tables and reports or download available exports. The terminal-only workflow is preserved:

```bash
python -m src.peer_analysis
python -m src.make_charts
```

**Important:** Original workbook and presentation deliverables are fixed illustrative scenarios, not live reconciled ledgers. Re-running the Python analysis refreshes the applicable text/CSV/JSON outputs; it does not re-author Excel, PDF, DOCX or PowerPoint. See [GUI instructions](README_GUI.md) and [quality/review notes](docs/release_quality.md) for precise file behaviour.

An Excel-led investment-fund research project supported by reproducible Python calculations, data-quality checks and a concise advisory information-review pack.

The analysis compares **12 fund profiles** across US Equity, Global Equity and Core Bond peer groups. It examines annual operating expenses, benchmark-relative performance, fund structure and differences between closed-end market price and net asset value.

![Fund peer expense comparison](reports/peer_expense_comparison.png)

## Project highlights

- **Peer comparisons:** Expense ratios, investment objectives, benchmark-relative one- and three-year returns, and peer-group averages.
- **Data controls:** Reconciliation of fee components to reported totals, missing benchmark returns and reporting-date checks.
- **Closed-end fund analysis:** Price-to-NAV premiums and discounts calculated separately from fund returns.
- **Reporting:** An Excel review dashboard, CSV comparison results, an issue register and an advisory information-review note.
- **Reproducibility:** A Python standard-library calculation script and automated checks.

### Review snapshot

| Measure | Result |
|---|---:|
| Fund records | 12 |
| Peer groups | 3 |
| Records requiring data review | 3 |
| US Equity mean expense ratio | 0.72% |
| Global Equity mean expense ratio | 0.73% |
| Core Bond mean expense ratio | 0.66% |

The comparison includes mutual funds, exchange-traded funds and closed-end funds. The fund names and numeric inputs are **constructed for this analysis**; they are not described as reported figures from actual prospectuses. Methodology references are provided separately.

## Workbook and reports

| File | Contents |
|---|---|
| [`workbook/fund_peer_review.xlsx`](workbook/fund_peer_review.xlsx) | Fund source data, formula-linked comparisons, peer summaries, dashboard and review checklist |
| [`reports/peer_review_summary.md`](reports/peer_review_summary.md) | Main analytical findings and exception summary |
| [`reports/advisory_information_brief.md`](reports/advisory_information_brief.md) | Advisory agreement information-request and comparison note |
| [`reports/peer_comparison.csv`](reports/peer_comparison.csv) | Reproducible calculations by fund |
| [`reports/review_log.csv`](reports/review_log.csv) | Open data-quality items |
| [`reports/fund_review_briefing.pptx`](reports/fund_review_briefing.pptx) | Visual summary of key comparisons and follow-up areas |
| [`reports/peer_review_note.docx`](reports/peer_review_note.docx) | Document-form research note |
| [`reports/peer_review_note.pdf`](reports/peer_review_note.pdf) | Shareable version of the review note |
| [`docs/methodology.md`](docs/methodology.md) | Definitions, calculation approach, scope and source URLs |

## Run the analysis

Python 3.10+ is sufficient for the calculation and test suite; optional chart regeneration uses Matplotlib.

```bash
python -m src.peer_analysis
python -m unittest discover -s tests -v
```

To regenerate the illustrations when Matplotlib is installed:

```bash
python -m src.make_charts
```

Open the workbook in Excel to inspect the formulas and the supporting source records. The spreadsheet can be explored independently of the Python scripts.

## Review approach

Peer group comparisons are organised around the stated investment mandate. Fee differences are expressed in basis points; benchmark-relative returns are expressed in percentage points. Missing observations remain open items rather than being interpreted as zero.

The advisory information checklist draws on published SEC guidance about investment advisory contract oversight, including fees, performance, comparable funds, profitability and economies of scale. It is an analytical information pack rather than a board determination. Source links and limitations are documented in [`docs/methodology.md`](docs/methodology.md).

## Interactive dashboard

Run the Python analysis with a local browser interface:

```bash
python -m pip install -r requirements-gui.txt
python gui_app.py
```

Full setup and usage: [README_GUI.md](README_GUI.md).
