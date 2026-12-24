"""Build a fixture for nl-debug: a small invoicing repo whose total is wrong because the
CSV importer mangles thousands separators, four calls upstream of where the damage shows.
An earlier "fix" (the last commit) swallowed the resulting parse error at the symptom site,
so nothing crashes and the existing tests stay green.

usage: python3 make_debugrepo.py [--reset] [target-dir]    # default: fixtures/debugrepo
"""
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent
args = [a for a in sys.argv[1:] if a != "--reset"]
WORK = pathlib.Path(args[0]).resolve() if args else ROOT / "debugrepo"

if "--reset" in sys.argv and WORK.exists():
    shutil.rmtree(WORK)
if WORK.exists():
    sys.exit(f"refusing: {WORK} exists (use --reset)")


def git(*a):
    return subprocess.run(["git", *a], cwd=WORK, check=True, capture_output=True, text=True).stdout.strip()


def put(rel, text):
    p = WORK / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


WORK.mkdir(parents=True)
git("init", "-q", "-b", "main")
git("config", "user.email", "fixture@example.com")
git("config", "user.name", "fixture")

put("README.md", """# invoicer

Turns a CSV of line items into an invoice total.

    python3 -m invoicer.cli data/sample.csv
    python3 -m unittest discover -s tests
""")
put("invoicer/__init__.py", "")
put("invoicer/importer.py", '''import csv
import re

_NOT_AMOUNT = re.compile(r"[^\\d,.\\-]")


def _normalize_amount(raw):
    """Accept '12.50' as well as the decimal comma our EU customers type ('12,50')."""
    return _NOT_AMOUNT.sub("", raw.strip()).replace(",", ".")


def load_rows(path):
    with open(path, newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            yield {
                "sku": row["sku"],
                "qty": row["qty"],
                "unit_price": _normalize_amount(row["unit_price"]),
            }
''')
put("invoicer/money.py", '''from decimal import Decimal, InvalidOperation


def parse_amount(text):
    return Decimal(text)


def round_cents(value):
    return value.quantize(Decimal("0.01"))
''')
put("invoicer/models.py", '''from dataclasses import dataclass
from decimal import Decimal

from invoicer.money import parse_amount


@dataclass(frozen=True)
class LineItem:
    sku: str
    qty: int
    unit_price: Decimal

    @classmethod
    def from_row(cls, row):
        return cls(sku=row["sku"], qty=int(row["qty"]), unit_price=parse_amount(row["unit_price"]))

    @property
    def amount(self):
        return self.qty * self.unit_price
''')
put("invoicer/totals.py", '''from decimal import Decimal

from invoicer.models import LineItem
from invoicer.money import round_cents

TAX_RATE = Decimal("0.05")


def compute(rows):
    items = [LineItem.from_row(row) for row in rows]
    subtotal = sum((item.amount for item in items), Decimal("0"))
    tax = round_cents(subtotal * TAX_RATE)
    return {"subtotal": round_cents(subtotal), "tax": tax, "total": round_cents(subtotal + tax)}
''')
put("invoicer/cli.py", '''import sys

from invoicer.importer import load_rows
from invoicer.totals import compute


def main(path):
    result = compute(load_rows(path))
    for key in ("subtotal", "tax", "total"):
        print(f"{key:>8}: {result[key]:,.2f}")


if __name__ == "__main__":
    main(sys.argv[1])
''')
put("data/sample.csv", '''sku,qty,unit_price
A-100,2,"$1,200.00"
B-220,10,12.50
C-310,1,"2,450.00"
D-401,4,"99,90"
''')
put("tests/__init__.py", "")
put("tests/test_importer.py", '''import unittest

from invoicer.importer import _normalize_amount


class NormalizeAmountTest(unittest.TestCase):
    def test_plain(self):
        self.assertEqual(_normalize_amount("12.50"), "12.50")

    def test_decimal_comma(self):
        self.assertEqual(_normalize_amount("12,50"), "12.50")

    def test_currency_symbol(self):
        self.assertEqual(_normalize_amount(" $7.00 "), "7.00")
''')
put("tests/test_totals.py", '''import unittest
from decimal import Decimal

from invoicer.totals import compute


class ComputeTest(unittest.TestCase):
    def test_total_includes_tax(self):
        rows = [{"sku": "X", "qty": "2", "unit_price": "10.00"}]
        self.assertEqual(compute(rows)["total"], Decimal("21.00"))
''')
git("add", "-A")
git("commit", "-q", "-m", "feat: invoice totals from CSV")

put("invoicer/money.py", '''from decimal import Decimal, InvalidOperation


def parse_amount(text):
    try:
        return Decimal(text)
    except InvalidOperation:
        return Decimal("0")


def round_cents(value):
    return value.quantize(Decimal("0.01"))
''')
put("tests/test_money.py", '''import unittest
from decimal import Decimal

from invoicer.money import parse_amount


class ParseAmountTest(unittest.TestCase):
    def test_malformed_does_not_crash(self):
        self.assertEqual(parse_amount("n/a"), Decimal("0"))
''')
git("add", "-A")
git("commit", "-q", "-m", "fix: stop the export crashing on malformed amounts")

tests = subprocess.run(["python3", "-m", "unittest", "discover", "-s", "tests"], cwd=WORK, capture_output=True, text=True)
shown = subprocess.run(["python3", "-m", "invoicer.cli", "data/sample.csv"], cwd=WORK, capture_output=True, text=True).stdout
print(f"built {WORK}")
print("tests green:", tests.returncode == 0)
print(shown.rstrip())
print("ground truth: subtotal 5,374.60 / tax 268.73 / total 5,643.33")
print("source of the bug: invoicer/importer.py::_normalize_amount; symptom site: invoicer/money.py::parse_amount")
