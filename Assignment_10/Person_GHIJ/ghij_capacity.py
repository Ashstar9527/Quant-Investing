"""MGT 595 Problem Set 10, Questions (g)-(j): trading costs and capacity.

Usage
  1. python ghij_capacity.py                -> validates, then writes output/*.csv and the Excel model
  2. open PS10_ghij_model.xlsx in Excel, let it recalculate, and save
  3. python ghij_capacity.py --check-excel  -> compares Excel's values with Python (no rebuild)

Inputs are read from ../Problem_Set10_2026.xlsx, which is never written to.
Units (as in the workbook): NAV $bn; turnover monthly decimal; volume $m per day;
returns and costs annual %; impact bps. f = trade size / one day's volume (decimal).

Baseline B0 = full-sample gross returns, original turnover and volume, NAV = $1bn.

(h) UNIT AMBIGUITY. "0.25 x (original turnover %)" does not say how to convert units.
  Interpretation A (used): g - 0.25*T, with T exactly as stored in row 23 (0.287 -> a
  0.0718 percentage-point cut), even though the cost formulas use 0.287 as 28.7%.
  Interpretation B (internal sensitivity only): g * (1 - 0.25*T), a relative cut.
"""
import hashlib
import sys
from pathlib import Path

import numpy as np
import openpyxl
import pandas as pd
from openpyxl.formula.translate import Translator
from openpyxl.styles import Alignment, Font, PatternFill
from scipy.optimize import brentq

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "Problem_Set10_2026.xlsx"
MODEL = HERE / "PS10_ghij_model.xlsx"
OUT = HERE / "output"
SRC_SHA1 = "636d8324db50860ccf9d95ab7b074f718f404ca6"
NAMES = ["SMB", "HML", "UMD", "COMBO", "STREV"]
COLS = "CDEFG"          # strategy columns in the workbook
FULL = "LMNOP"          # full-sample gross-return columns (row 4)
NAV0 = 1.0

# Scenario levers: turnover x, volume x, gross return x (per strategy),
# additive cut coefficient (h, A), relative cut coefficient (h, B).
ONES = [1.0] * 5
J_KEEP = [1 - 1/2, 1 - 1/3, 1 - 1/6, 1 - 1/3, 1 - 5/6]
J_KEEP_XL = ["=1-1/2", "=1-1/3", "=1-1/6", "=1-1/3", "=1-5/6"]
SCENARIOS = {
    "B0":  dict(t=1.0,  v=1.0, keep=ONES,   add=0.0,  rel=0.0),
    "G":   dict(t=0.75, v=1.0, keep=ONES,   add=0.0,  rel=0.0),
    "H":   dict(t=0.75, v=1.0, keep=ONES,   add=0.25, rel=0.0),
    "I":   dict(t=1.0,  v=2.0, keep=ONES,   add=0.0,  rel=0.0),
    "J":   dict(t=1.0,  v=2.0, keep=J_KEEP, add=0.0,  rel=0.0),
    "H_B": dict(t=0.75, v=1.0, keep=ONES,   add=0.0,  rel=0.25),
}
MAIN = [("G", "B0"), ("H", "B0"), ("H", "G"), ("I", "B0"), ("J", "B0"), ("J", "I")]
SENS = [("H_B", "B0"), ("H_B", "G")]


def sha1(path):
    return hashlib.sha1(path.read_bytes()).hexdigest()


# ---------------------------------------------------------------- model
def read_inputs():
    ws = openpyxl.load_workbook(SRC, data_only=True, read_only=False).active
    row = lambda r, cols=COLS: np.array([float(ws[f"{c}{r}"].value) for c in cols])
    inp = dict(g=row(4, FULL), T=row(23), N=row(24), A=row(26), B=row(27), C=row(28), V=row(29))
    cached = {r: ws[f"C{r}"].value for r in (21, 31, 32, 33, 34, 35, 37, 38)}
    return inp, cached


def apply_levers(inp, t, v, keep, add, rel):
    s = dict(inp)
    s["g"] = inp["g"] * np.array(keep) * (1 - rel * inp["T"]) - add * inp["T"]
    s["T"] = inp["T"] * t
    s["V"] = inp["V"] * v
    return s


def workbook_chain(s, nav):
    """Rows 31-38, transcribed one for one from the original SMB column."""
    r31 = 1000 * s["T"] * nav / s["N"]
    r32 = 100 * r31 / s["V"]
    r33 = s["A"] + (r32 / 100) * s["B"] + s["C"] * np.sqrt(r32 / 100)
    r34 = (r33 / 10000) * r31 * s["N"]
    r35 = 12 * 100 * r34 / (nav * 1000)
    r37 = s["g"] - r35
    r38 = r37 / 100 * nav * 1000
    return {31: r31, 32: r32, 33: r33, 34: r34, 35: r35, 37: r37, 38: r38}


def min_gross(s):
    """Cost (annual %) in the limit NAV -> 0; capacity is positive only if g exceeds it."""
    return 0.12 * s["T"] * s["A"]


def breakeven(s):
    """Closed-form NAV ($bn) where net return = 0; NaN where no positive capacity exists."""
    nav = np.full(5, np.nan)
    ok = s["g"] > min_gross(s)                      # screened before solving
    g, T, A, B, C, V, N = (s[k][ok] for k in "gTABCVN")
    root_f = (-C + np.sqrt(C**2 + 4 * B * (g / (0.12 * T) - A))) / (2 * B)
    nav[ok] = root_f**2 * N * V / (1000 * T)
    return nav


def evaluate(s):
    ch = workbook_chain(s, NAV0)
    be = breakeven(s)
    return pd.DataFrame({
        "gross_pct": s["g"], "cost_pct": ch[35], "net_pct": ch[37], "profit_musd": ch[38],
        "min_gross_pct": min_gross(s), "breakeven_bn": be,
        "f_at_breakeven_pct": 100 * 1000 * s["T"] * be / (s["N"] * s["V"]),
    }, index=NAMES)


def compare(res, pairs):
    frames = []
    for new, ref in pairs:
        n, r = res[new], res[ref]
        d = n.copy()
        d["cost_saving_pp"] = r.cost_pct - n.cost_pct
        d["gross_loss_pp"] = r.gross_pct - n.gross_pct
        d["net_change_pp"] = n.net_pct - r.net_pct
        d["profit_change_musd"] = n.profit_musd - r.profit_musd
        d["ref_breakeven_bn"] = r.breakeven_bn
        d["capacity_change_bn"] = n.breakeven_bn - r.breakeven_bn
        d["capacity_change_pct"] = 100 * (n.breakeven_bn / r.breakeven_bn - 1)
        d.insert(0, "strategy", NAMES)
        d.insert(0, "versus", ref)
        d.insert(0, "scenario", new)
        frames.append(d)
    return pd.concat(frames, ignore_index=True)


# ---------------------------------------------------------------- validation
def validate(inp, cached, S, res):
    log = []

    def check(name, error, tol):
        """Pass if the largest absolute error is within tol."""
        e = float(np.max(np.abs(error)))
        log.append(dict(check=name, max_error=e, tolerance=tol, passed=bool(e <= tol)))

    def require(name, cond):
        log.append(dict(check=name, max_error=np.nan, tolerance=np.nan, passed=bool(np.all(cond))))

    check("Source: SMB C31:C35, C37:C38 reproduced (recent return, as shipped)",
          [v[0] - cached[r] for r, v in
           workbook_chain({**inp, "g": np.full(5, cached[21])}, NAV0).items()], 1e-12)

    navs = [0.01, 1.0, 2.0, 50.0]
    diff = []
    for s in S.values():
        for nav in navs:
            f = 1000 * s["T"] * nav / (s["N"] * s["V"])
            diff.append(0.12 * s["T"] * (s["A"] + s["B"] * f + s["C"] * np.sqrt(f))
                        - workbook_chain(s, nav)[35])
    check("Simplified cost formula = row-by-row chain (6 scenarios, 4 NAVs)", diff, 1e-10)

    rel, resid, sign_ok, none_ok, n_root, none = [], [], [], [], 0, []
    for key, s in S.items():
        be = res[key].breakeven_bn.to_numpy()
        for k in range(5):
            net = lambda x: workbook_chain(s, x)[37][k]
            if np.isnan(be[k]):
                none.append(f"{key}/{NAMES[k]}")
                # Net return must be negative at every NAV tested, down to a tiny fund.
                none_ok.append(all(net(x) < 0 for x in np.logspace(-12, 4, 60)))
                continue
            hi = 1e-6
            while net(hi) > 0:                      # bracket without using the closed form
                hi *= 2
            root = brentq(net, 1e-12, hi, xtol=1e-14, rtol=1e-14)
            rel.append(be[k] / root - 1)
            resid.append(net(be[k]))
            sign_ok.append(net(be[k] * (1 - 1e-6)) > 0 > net(be[k] * (1 + 1e-6)))
            n_root += 1
    check(f"Break-even: closed form vs brentq, relative error ({n_root} cases)", rel, 1e-8)
    check("Break-even: |net return| at NAV* (pp)", resid, 1e-10)
    require("Break-even: net > 0 just below NAV*, < 0 just above", sign_ok)
    require("No positive capacity exactly where expected: J/STREV, H_B/STREV",
            sorted(none) == ["H_B/STREV", "J/STREV"])
    require("No-capacity cases: net return < 0 at all 60 NAVs tested ($1e-12bn-$10,000bn)", none_ok)

    b, g, h, i, j, hb = (res[k] for k in ("B0", "G", "H", "I", "J", "H_B"))
    require("(g) Break-even capacity rises by more than 1/3",
            g.breakeven_bn / b.breakeven_bn > 4 / 3)

    T, A, B, C = (inp[k] for k in "TABC")
    f0 = 1000 * T * NAV0 / (inp["N"] * inp["V"])
    impact = lambda f: A + B * f + C * np.sqrt(f)
    m_eff = (impact(f0) - 0.75 * impact(0.75 * f0)) / 0.25
    check("(g) Cost saving = 0.03*T*M_eff", (b.cost_pct - g.cost_pct) - 0.03 * T * m_eff, 1e-12)
    for lab, r, hurdle in (("A", h, np.full(5, 0.25 / 0.03)), ("B", hb, inp["g"] * 0.25 / 0.03)):
        check(f"(h-{lab}) Net change = cost saving - gross loss",
              (r.net_pct - b.net_pct)
              - ((b.cost_pct - r.cost_pct) - (b.gross_pct - r.gross_pct)), 1e-12)
        require(f"(h-{lab}) Sign of net change agrees with M_eff hurdle",
                (r.net_pct - b.net_pct > 0) == (m_eff > hurdle))
    check("(h) Zero return cut reproduces (g) (net, break-even)",
          (evaluate(apply_levers(inp, 0.75, 1, ONES, 0, 0)) - g)[["net_pct", "breakeven_bn"]], 0)
    check("(h-A) Gross cut = 0.25 x stored turnover", (b.gross_pct - h.gross_pct) - 0.25 * T, 1e-12)

    check("(i) Break-even capacity exactly doubles (ratio - 2)",
          i.breakeven_bn / b.breakeven_bn - 2, 1e-12)
    check("(i) Net gain = 0.12*T*[B*f/2 + C*sqrt(f)*(1-1/sqrt(2))]",
          (i.net_pct - b.net_pct)
          - 0.12 * T * (B * f0 / 2 + C * np.sqrt(f0) * (1 - 1 / np.sqrt(2))), 1e-12)
    check("(j) Costs equal (i) costs at $1bn", j.cost_pct - i.cost_pct, 0)
    check("(j) Net difference from (i) = gross-return cut",
          (i.net_pct - j.net_pct) - inp["g"] * np.array([1/2, 1/3, 1/6, 1/3, 5/6]), 1e-12)
    check("(j) Multipliers of 1 reproduce (i) (net, break-even)",
          (evaluate(apply_levers(inp, 1, 2, ONES, 0, 0)) - i)[["net_pct", "breakeven_bn"]], 0)
    return pd.DataFrame(log)


# ---------------------------------------------------------------- Excel model
HEAD = PatternFill("solid", fgColor="D9E1F2")
LEVER = PatternFill("solid", fgColor="FFFF00")


def put(ws, ref, value, color="000000", fmt=None, bold=False, fill=None):
    c = ws[ref]
    c.value = value
    c.font = Font(name="Arial", size=10, color=color, bold=bold)
    if fmt:
        c.number_format = fmt
    if fill:
        c.fill = fill
    return c


SCEN_TITLES = {
    "B0": "Baseline B0: full-sample returns, original turnover and volume",
    "G": "(g) Turnover x 0.75; gross returns unchanged",
    "H": "(h) Turnover x 0.75; gross return less 0.25 x stored turnover (Interpretation A)",
    "I": "(i) Daily volume x 2; original turnover; gross returns unchanged",
    "J": "(j) Daily volume x 2; gross returns cut by 1/2, 1/3, 1/6, 1/3, 5/6",
    "H_B": "INTERNAL SENSITIVITY: (h) Interpretation B, gross return x (1 - 0.25 x turnover)",
}
# Output columns of the comparison tables: header, CSV field, kind
TABLE = [
    ("Gross return (%)", "gross_pct", "0.0000"), ("Trading cost (%)", "cost_pct", "0.0000"),
    ("Net return (%)", "net_pct", "0.0000"), ("Dollar profit ($m/yr)", "profit_musd", "0.00"),
    ("Cost saving (pp)", "cost_saving_pp", "0.0000"), ("Gross return lost (pp)", "gross_loss_pp", "0.0000"),
    ("Net return change (pp)", "net_change_pp", "0.0000"),
    ("Profit change ($m/yr)", "profit_change_musd", "0.00"),
    ("Reference break-even ($bn)", "ref_breakeven_bn", "#,##0.00"),
    ("Scenario break-even ($bn)", "breakeven_bn", "#,##0.00"),
    ("Capacity change ($bn)", "capacity_change_bn", "#,##0.00"),
    ("Capacity change (%)", "capacity_change_pct", "0.0"),
    ("f at scenario break-even (%)", "f_at_breakeven_pct", "0.0"),
]


def scenario_sheet(wb, key):
    """Rows 18-38 keep the original addresses; levers sit above, break-even below."""
    src, ws, p = wb["Sheet1"], wb.create_sheet(key), SCENARIOS[key]
    ws.column_dimensions["B"].width = 52
    for c in COLS:
        ws.column_dimensions[c].width = 13
    put(ws, "B2", SCEN_TITLES[key], bold=True)
    put(ws, "B3", "Blue = scenario input, green = link to Sheet1, black = formula. "
                  "Rows 31-38 use the original Sheet1 formulas.")
    levers = [(5, "Turnover multiplier", [p["t"]] * 5), (6, "Daily volume multiplier", [p["v"]] * 5),
              (7, "Gross return multiplier (j)", J_KEEP_XL if key == "J" else p["keep"]),
              (8, "Cut coefficient x stored turnover, in pp (h, Interpretation A)", [p["add"]] * 5),
              (9, "Cut coefficient x stored turnover, relative (h, Interpretation B)", [p["rel"]] * 5)]
    for r, label, vals in levers:
        put(ws, f"B{r}", label)
        for c, v in zip(COLS, vals):
            put(ws, f"{c}{r}", v, "0000FF", "0.0000", fill=LEVER)
    for r in range(18, 39):                         # copy labels from the original sheet
        if src[f"B{r}"].value:
            put(ws, f"B{r}", src[f"B{r}"].value.strip(), bold=r in (20, 25, 30))
    put(ws, "B19", "NAV input ($ billion)")
    put(ws, "B21", "Full-sample gross return (annualized %)")
    put(ws, "B22", "Scenario gross return (annualized %)")
    put(ws, "B23", "Scenario turnover (monthly, decimal)")
    put(ws, "B34", "Total dollar costs ($ million per MONTH)")
    put(ws, "B35", "Total costs (annual % of NAV)")
    put(ws, "B38", "Dollar profits ($ million per YEAR)")
    for r, label in [(40, "Break-even capacity (net return = 0)"),
                     (41, "Minimum gross return for positive capacity (%)"), (42, "Positive capacity?"),
                     (43, "Break-even market impact (bps)"), (44, "Square root of f at break-even"),
                     (45, "Break-even NAV ($ billion)"), (46, "f at break-even (% of one day's volume)"),
                     (47, "Check: net return at break-even NAV (%)")]:
        put(ws, f"B{r}", label, bold=r == 40)
    for k, c in enumerate(COLS):
        put(ws, f"{c}18", NAMES[k], bold=True, fill=HEAD)
        put(ws, f"{c}19", NAV0, "0000FF", "#,##0.00", fill=LEVER)
        put(ws, f"{c}21", f"=Sheet1!{FULL[k]}4", "008000", "0.0000")
        put(ws, f"{c}22", f"={c}21*{c}7*(1-{c}9*Sheet1!{c}23)-{c}8*Sheet1!{c}23", "008000", "0.0000")
        put(ws, f"{c}23", f"=Sheet1!{c}23*{c}5", "008000", "0.0000")
        put(ws, f"{c}24", f"=Sheet1!{c}24", "008000", "#,##0")
        for r in (26, 27, 28):
            put(ws, f"{c}{r}", f"=Sheet1!{c}{r}", "008000", "0.0000")
        put(ws, f"{c}29", f"=Sheet1!{c}29*{c}6", "008000", "0.000")
        for r in (31, 32, 33, 34, 35, 37, 38):      # exact original formulas, column-shifted
            f = Translator(src[f"C{r}"].value, f"C{r}")
            put(ws, f"{c}{r}", f.translate_formula(f"{c}{r}"), fmt="0.0000")
        put(ws, f"{c}41", f"=12*{c}23*{c}26/100", fmt="0.0000")
        put(ws, f"{c}42", f'=IF({c}22>{c}41,"Yes","No")')
        put(ws, f"{c}43", f"=100*{c}22/(12*{c}23)", fmt="0.0000")
        put(ws, f"{c}44", f'=IF({c}42="Yes",(-{c}28+SQRT({c}28^2+4*{c}27*({c}43-{c}26)))/(2*{c}27),"n/a")',
            fmt="0.0000")
        put(ws, f"{c}45", f'=IF({c}42="Yes",{c}44^2*{c}24*{c}29/(1000*{c}23),"None")', fmt="#,##0.0000")
        put(ws, f"{c}46", f'=IF({c}42="Yes",100*{c}44^2,"n/a")', fmt="0.00")
        f_be = f"(1000*{c}23*{c}45/({c}24*{c}29))"
        put(ws, f"{c}47", f'=IF({c}42="Yes",{c}22-12*{c}23/100*({c}26+{c}27*{f_be}+{c}28*SQRT({f_be})),"n/a")',
            fmt="0.0E+00")
        for r in range(42, 48):
            ws[f"{c}{r}"].alignment = Alignment(horizontal="right")
    ws.freeze_panes = "C4"


def table_sheet(wb, title, pairs, notes):
    """Comparison tables; each row links live to its scenario and reference sheets."""
    ws = wb.create_sheet(title)
    heads = ["Scenario", "Versus", "Strategy"] + [t[0] for t in TABLE]
    letters = [openpyxl.utils.get_column_letter(n + 1) for n in range(len(heads))]
    for L, h in zip(letters, heads):
        put(ws, f"{L}1", h, bold=True, fill=HEAD).alignment = Alignment(wrap_text=True, vertical="top")
        ws.column_dimensions[L].width = 13
    row = 2
    for n, o in pairs:
        for c, name in zip(COLS, NAMES):
            both = f'AND({n}!{c}42="Yes",{o}!{c}42="Yes")'
            f = [f"={n}!{c}22", f"={n}!{c}35", f"={n}!{c}37", f"={n}!{c}38",
                 f"={o}!{c}35-{n}!{c}35", f"={o}!{c}22-{n}!{c}22", f"={n}!{c}37-{o}!{c}37",
                 f"={n}!{c}38-{o}!{c}38", f"={o}!{c}45", f"={n}!{c}45",
                 f'=IF({both},{n}!{c}45-{o}!{c}45,"n/a")',
                 f'=IF({both},100*({n}!{c}45/{o}!{c}45-1),"n/a")', f"={n}!{c}46"]
            for L, v in zip(letters, [n, o, name]):
                put(ws, f"{L}{row}", v)
            for L, v, t in zip(letters[3:], f, TABLE):
                put(ws, f"{L}{row}", v, "008000", t[2]).alignment = Alignment(horizontal="right")
            row += 1
    for k, text in enumerate(notes):
        put(ws, f"A{row + 1 + k}", text)
    ws.freeze_panes = "D2"


def build_model():
    wb = openpyxl.load_workbook(SRC)                # Sheet1 is carried over unchanged
    for key in SCENARIOS:
        scenario_sheet(wb, key)
    table_sheet(wb, "Results", MAIN, [
        "Net returns, costs and profits use a $1bn NAV. Break-even NAV is solved separately. pp = percentage points.",
        "Baseline B0: full-sample gross returns (Sheet1 L4:P4, labelled 1926-2026; the assignment says 1926-2015).",
        "Turnover is monthly, as in the workbook; the assignment calls it annual. COMBO uses its own workbook inputs.",
        "(h) ambiguity: Interpretation A subtracts 0.25 x turnover as stored (0.287 gives 0.0718 pp), although the "
        "cost formulas use 0.287 as 28.7%.",
        "'None' = no positive break-even NAV: gross return is below cost even as NAV approaches 0. Changes are then n/a.",
        "f = one month's trade per stock as a % of one day's volume.",
    ])
    table_sheet(wb, "Sensitivity_hB", SENS, [
        "Internal check only: (h) under Interpretation B, a relative cut of 0.25 x monthly turnover.",
    ])
    wb.move_sheet("Results", -(len(wb.sheetnames) - 3))
    wb.calculation.fullCalcOnLoad = True
    wb.save(MODEL)


def check_excel(res):
    """Compare every Excel-computed scenario and table value with Python."""
    wb = openpyxl.load_workbook(MODEL, data_only=True)
    formulas, source = openpyxl.load_workbook(MODEL), openpyxl.load_workbook(SRC)
    worst, count, bad = 0.0, 0, []

    def cmp(where, x, y, missing):
        nonlocal worst, count
        count += 1
        if pd.isna(y):
            if x != missing:
                bad.append((where, x, y))
        elif not isinstance(x, (int, float)) or abs(x - y) > 1e-9 * max(1, abs(y)):
            bad.append((where, x, y))
        else:
            worst = max(worst, abs(x - y) / max(1, abs(y)))

    fields = {22: "gross_pct", 35: "cost_pct", 37: "net_pct", 38: "profit_musd",
              41: "min_gross_pct", 45: "breakeven_bn", 46: "f_at_breakeven_pct"}
    for key, r in res.items():
        for c, name in zip(COLS, NAMES):
            for row, fld in fields.items():
                cmp(f"{key}!{c}{row}", wb[key][f"{c}{row}"].value, r.loc[name, fld],
                    "None" if row == 45 else "n/a")
    for title, pairs in (("Results", MAIN), ("Sensitivity_hB", SENS)):
        for k, rec in compare(res, pairs).iterrows():
            for m, (_, fld, _) in enumerate(TABLE):
                cmp(f"{title} r{k + 2} {fld}", wb[title].cell(k + 2, m + 4).value, rec[fld],
                    "None" if fld in ("breakeven_bn", "ref_breakeven_bn") else "n/a")
    errs = [f"{w.title}!{c.coordinate}" for w in wb for r in w.iter_rows() for c in r
            if isinstance(c.value, str) and c.value.startswith("#")]
    same = all(source["Sheet1"][c.coordinate].value == c.value
               for r in formulas["Sheet1"].iter_rows() for c in r)
    ok = not bad and not errs and same
    print(f"Excel vs Python: {count} values compared, {len(bad)} mismatches, "
          f"worst relative error {worst:.1e}, {len(errs)} error cells, Sheet1 unchanged: {same}")
    for b in bad[:10]:
        print("  mismatch", b)
    return ok


def main():
    assert sha1(SRC) == SRC_SHA1, "Source workbook differs from the audited version"
    inp, cached = read_inputs()
    S = {k: apply_levers(inp, **p) for k, p in SCENARIOS.items()}
    res = {k: evaluate(s) for k, s in S.items()}
    if "--check-excel" in sys.argv:
        sys.exit(0 if check_excel(res) else 1)

    log = validate(inp, cached, S, res)
    print(log.to_string(index=False))
    if not log.passed.all():
        sys.exit("VALIDATION FAILED: no outputs written")
    OUT.mkdir(exist_ok=True)
    base = res["B0"].rename_axis("strategy").reset_index()
    base.insert(0, "scenario", "B0")
    pd.concat([base, compare(res, MAIN)], ignore_index=True).to_csv(OUT / "results_ghij.csv", index=False)
    compare(res, SENS).to_csv(OUT / "sensitivity_h_B.csv", index=False)
    log.to_csv(OUT / "validation.csv", index=False)
    build_model()
    assert sha1(SRC) == SRC_SHA1, "Source workbook changed during the run"
    print(f"\nAll {len(log)} checks passed; source checksum unchanged. Wrote {MODEL.name} and output/.")


if __name__ == "__main__":
    main()
