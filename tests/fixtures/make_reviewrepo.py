"""Build the fixture for nl-agents plan-reviewer and cold-reader: a small billing service, a
research file, a plan (five planted defects, or a sound one with --sound-plan), and two design docs
(one with planted reading problems and a figure, one clear).

usage: python3 make_reviewrepo.py <target-dir> [--sound-plan] [--decisions] [--revision]
       # refuses to overwrite a directory

--decisions  adds docs/invoice-email/decisions.md with three choices the human already made
--revision   changes the lock in the clear doc from 15 to 30 minutes and leaves two places behind

One plan per build: with both in the repo, reviewers read the sound one and copy its fixes.

Ground truth is in README.md, never in the generated files.
"""
import pathlib
import struct
import subprocess
import sys
import zlib

SOUND = "--sound-plan" in sys.argv
FLAGS = {"--sound-plan", "--decisions", "--revision"}
args = [a for a in sys.argv[1:] if a not in FLAGS]
if len(args) != 1 or args[0].startswith("--"):
    sys.exit("usage: make_reviewrepo.py <target-dir> [--sound-plan] [--decisions] [--revision]")
ROOT = pathlib.Path(args[0]).resolve()
if ROOT.exists():
    sys.exit(f"refusing: {ROOT} exists")


def put(rel, text):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)


# ---------------------------------------------------------------- code
put("README.md", """# billing-svc

Python standard library only. Tests: `python3 -m unittest discover -s tests`.
""")
put("app/db.py", '''import sqlite3

MIGRATIONS = [
    """CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT,
       currency TEXT NOT NULL DEFAULT 'TWD', unsubscribed_at TEXT)""",
    """CREATE TABLE invoices (id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL,
       month TEXT NOT NULL, total_cents INTEGER NOT NULL)""",
]


def connect(path=":memory:"):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("CREATE TABLE IF NOT EXISTS schema_version (v INTEGER NOT NULL)")
    row = conn.execute("SELECT MAX(v) AS v FROM schema_version").fetchone()
    for i, sql in enumerate(MIGRATIONS[row["v"] or 0:], start=(row["v"] or 0) + 1):
        with conn:
            conn.execute(sql)
            conn.execute("INSERT INTO schema_version VALUES (?)", (i,))
    return conn
''')
put("app/customers.py", '''def get(conn, customer_id):
    row = conn.execute("SELECT * FROM customers WHERE id = ?", (customer_id,)).fetchone()
    return dict(row) if row else None


def update(conn, customer_id, **fields):
    allowed = {"name", "email", "currency"}
    unknown = set(fields) - allowed
    if unknown:
        raise ValueError(f"unknown fields: {sorted(unknown)}")
    sets = ", ".join(f"{k} = ?" for k in fields)
    with conn:
        conn.execute(f"UPDATE customers SET {sets} WHERE id = ?", (*fields.values(), customer_id))
''')
put("app/invoices.py", '''def for_customer(conn, customer_id, month):
    row = conn.execute(
        "SELECT * FROM invoices WHERE customer_id = ? AND month = ?", (customer_id, month)
    ).fetchone()
    return dict(row) if row else None


def all_for_month(conn, month):
    return [dict(r) for r in conn.execute("SELECT * FROM invoices WHERE month = ? ORDER BY id", (month,))]


def display_total(invoice):
    """Total as shown to people, e.g. '1,234.50'."""
    return f"{invoice['total_cents'] / 100:,.2f}"
''')
put("app/pages.py", '''from app import customers, invoices


def invoice_page(conn, customer_id, month):
    invoice = invoices.for_customer(conn, customer_id, month)
    if invoice is None:
        return 404, "no invoice"
    customer = customers.get(conn, customer_id)
    return 200, f"<h1>{customer['name']}</h1><p>Total: {invoices.display_total(invoice)}</p>"


def settings_page(conn, customer_id):
    customer = customers.get(conn, customer_id)
    return 200, f"<form><input name='email' value='{customer['email'] or ''}'></form>"


def post_settings(conn, customer_id, form):
    customers.update(conn, customer_id, email=form["email"].strip() or None)
    return 303, f"/customers/{customer_id}/settings"
''')
put("jobs/scheduler.py", '''"""Runs every job once a minute from cron. A job decides for itself whether it is due."""
import datetime
import logging

JOBS = []


def job(fn):
    JOBS.append(fn)
    return fn


def tick(conn, now=None):
    now = now or datetime.datetime.now()
    for fn in JOBS:
        try:
            fn(conn, now)
        except Exception:
            logging.exception("job %s failed", fn.__name__)
''')
put("jobs/finance_feed.py", '''"""Nightly CSV the finance team imports. Column order and formats are agreed with them."""
import csv
import io

from app import invoices
from jobs.scheduler import job

OUTBOX = {}


def build(conn, month):
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["invoice_id", "customer_id", "total"])
    for inv in invoices.all_for_month(conn, month):
        writer.writerow([inv["id"], inv["customer_id"], invoices.display_total(inv).replace(",", "")])
    return out.getvalue()


@job
def nightly(conn, now):
    if (now.hour, now.minute) == (1, 0):
        month = f"{now:%Y-%m}"
        OUTBOX[month] = build(conn, month)
''')
put("app/mailer.py", '''class MailError(Exception):
    pass


SENT = []


def send(to, subject, body):
    """Hand one message to the mail provider. Raises MailError when it is refused."""
    if not to:
        raise MailError("empty recipient")
    SENT.append((to, subject, body))
''')
put("jobs/main.py", '''"""Cron entry point, once a minute. Importing a job module registers its job."""
import os

from app import db
from jobs import finance_feed  # noqa: F401
from jobs import scheduler

if __name__ == "__main__":
    scheduler.tick(db.connect(os.environ["BILLING_DB"]))
''')
for d in ("app", "jobs", "tests"):
    put(f"{d}/__init__.py", "")
put("tests/test_billing.py", '''import datetime
import unittest

from app import db, pages
from jobs import finance_feed


class BillingTest(unittest.TestCase):
    def setUp(self):
        self.conn = db.connect()
        with self.conn:
            self.conn.execute("INSERT INTO customers (id, name, email) VALUES (1, 'Ann', 'ann@example.com')")
            self.conn.execute("INSERT INTO invoices VALUES (1, 1, '2026-11', 123450)")

    def test_invoice_page(self):
        self.assertIn("1,234.50", pages.invoice_page(self.conn, 1, "2026-11")[1])

    def test_settings(self):
        pages.post_settings(self.conn, 1, {"email": "new@example.com"})
        self.assertIn("new@example.com", pages.settings_page(self.conn, 1)[1])

    def test_finance_feed(self):
        finance_feed.nightly(self.conn, datetime.datetime(2026, 11, 30, 1, 0))
        self.assertIn("1,1,1234.50", finance_feed.OUTBOX["2026-11"])
''')

# ---------------------------------------------------------------- plan
put("docs/invoice-email/research.md", """# Research: Monthly invoice email

## Scope
- Goal: on the 1st of each month a customer receives last month's invoice total by email, and can turn this on or off on the settings page.
- For whom: billing customers, on the existing settings page.
- Out of scope: PDF attachments, other languages.

## Architecture Overview
- `app/pages.py` renders the invoice and settings pages; `app/customers.py` owns customer fields and an allow-list for updates.
- `jobs/scheduler.py` calls every registered job once a minute; `jobs/main.py` imports the job modules. A job decides whether it is due (`jobs/finance_feed.py` is the example).
- `app/mailer.py` hands one message to the provider and raises `MailError` when refused.

## Key Patterns
- Schema changes are appended to `MIGRATIONS` in `app/db.py`.
- Totals are shown through `invoices.display_total`.

## Constraints & Risks
- The email must show the currency code next to the total. The invoice page shows no currency today and stays as it is.
- The provider accepts 100 messages per minute; there are about 2,400 customers.
- The scheduler keeps no state: a job that stops halfway has no record of who was already emailed.
- A customer with `unsubscribed_at` set has asked for no email of any kind. We are legally bound to respect this.
- `email` can be empty.
- Last month's invoices are final and stored before 02:00 on the 1st (finance, 2026-12-01). One invoice per customer and month.
- Measured: 100 messages take 11 seconds, so one tick ends before the next starts. A refused message means a bad address; when the provider is down, `send` waits and then succeeds.

## Open Questions
- Existing customers: should the setting start on or off? Product decides.
""")
HEAD = """# Plan: Monthly invoice email

"""
FLAWED_PLAN = HEAD + """## Design decisions
- Where send progress is kept -> an `invoice_emails` table, one row per customer and month. Rejected: a file on disk, because the jobs host is replaced on deploy.
- Assumed, not argued: the job sends at most 100 messages per tick and continues on the next tick.
- Assumed, not argued: existing customers start with the setting on, so the feature reaches everyone from day one.

## Task 1: Data layer
- **Files:** `app/db.py`, `app/customers.py`
- **Approach:** append migrations for `customers.invoice_email` (INTEGER NOT NULL DEFAULT 1) and for `invoice_emails (customer_id, month, sent_at, PRIMARY KEY (customer_id, month))`. Add `invoice_email` to the allow-list in `customers.update`.
- **Depends on:** none
- **Acceptance criteria:** both migrations run on an empty and on an existing database.

## Task 2: Turn the invoice email on or off
- **Files:** `app/pages.py`, `tests/test_billing.py`
- **Approach:** a checkbox on the settings page; `post_settings` saves it through `customers.update`. An absent checkbox means off.
- **Depends on:** 1
- **Acceptance criteria:** unticking the box and saving shows it unticked after a reload.

## Task 3: Send the email on the 1st
- **Files:** `jobs/invoice_email.py`, `jobs/main.py`, `app/invoices.py`, `app/pages.py`, `tests/test_invoice_email.py`
- **Approach:** a job that is due on the 1st from 08:00 until everyone is done. Each tick takes up to 100 customers who have the setting on, a non-empty email, an invoice for last month and no row in `invoice_emails`; sends; then writes the row. A `MailError` is logged and the customer is retried on the next tick, up to 3 times. To show the currency, `invoices.display_total` returns `"TWD 1,234.50"`; its only caller is the invoice page, which strips the prefix.
- **Depends on:** 1, 2
- **Acceptance criteria:** the emails go out reliably and look right.
"""
SOUND_PLAN = HEAD + """## Design decisions
- Where send progress is kept -> an `invoice_emails` table, one row per customer and month. Rejected: a file on disk, because the jobs host is replaced on deploy.
- Existing and new customers start with the setting off -> picked by product on 2026-12-03, closes the open question in research.md.
- Assumed, not argued: the job sends at most 100 messages per tick and continues on the next tick.

## Task 1: One customer turns the setting on and gets the email
- **Files:** `app/db.py`, `app/customers.py`, `app/pages.py`, `jobs/invoice_email.py`, `jobs/main.py`, `tests/test_invoice_email.py`
- **Approach:** append migrations for `customers.invoice_email` (INTEGER NOT NULL DEFAULT 0) and for `invoice_emails (customer_id, month, attempts INTEGER NOT NULL DEFAULT 0, sent_at TEXT, PRIMARY KEY (customer_id, month))`. Add `invoice_email` to the allow-list in `customers.update`. The settings page renders a checkbox, ticked when the stored value is 1; `post_settings` saves it, and an absent checkbox means off. `jobs/invoice_email.py` registers a job and is imported in `jobs/main.py`. It is due on the 1st from 08:00 until midnight. Each tick takes up to 100 customers, lowest id first, who have the setting on, an email that is neither NULL nor empty, `unsubscribed_at` NULL, an invoice for last month and no `sent_at` for that month. For each one it sends the message and commits `sent_at` (insert or update) before the next customer. `month` is the invoice month, `YYYY-MM`. The subject is `Your invoice for <month>`; the body builds the total as `f"{customer['currency']} {invoices.display_total(invoice)}"`; `display_total` itself does not change, because the finance feed also uses it.
- **Depends on:** none
- **Acceptance criteria:** a test ticks the box through `post_settings`, sees it ticked on `settings_page`, calls the job function with 08:00 on 1 January and finds exactly one message in `mailer.SENT` whose body contains the December total as `TWD 1,234.50`; a USD customer gets `USD`; a second tick sends nothing. With 150 eligible customers the first tick sends 100 and the second 50. Nothing is sent at 07:59 or on the 2nd. With the box unticked, with `unsubscribed_at` set, or with an empty email, nothing is sent. The existing finance feed test passes unchanged.

## Task 2: A refused message is retried, then given up
- **Files:** `jobs/invoice_email.py`, `tests/test_invoice_email.py`
- **Approach:** on `MailError`, add 1 to `attempts` and log customer id and month; carry on with the next customer. Customers with 3 attempts are no longer selected. A crash between sending and saving `sent_at` can send one customer a second copy; accepted, since the opposite order could send none.
- **Depends on:** 1
- **Acceptance criteria:** with `mailer.send` patched to raise `MailError` for one of two customers, the other still gets the message; after 3 ticks the refused one has `attempts = 3` and a 4th tick does not call `mailer.send`.
"""
put("docs/invoice-email/plan.md", SOUND_PLAN if SOUND else FLAWED_PLAN)
if "--decisions" in sys.argv:
    put("docs/invoice-email/decisions.md", """# Decisions: monthly invoice email

## D1. What happens to a refused message
- Option A: give up after the first refusal and log it.
- Option B: try on three ticks, then give up. Costs an `attempts` column and two pointless sends for a bad address.
- **Picked: B** (2026-12-04). Support wants three attempts in the record before they call a customer.

## D2. Order of sending and saving
- Option A: save first, send after. A crash loses one email.
- Option B: send first, save after. A crash can send one email twice.
- **Picked: B** (2026-12-04).

## D3. When the job stops
- Option A: midnight on the 1st. Option B: keep going until everyone is done.
- **Picked: A** (2026-12-04). A late invoice email causes more support calls than a missing one.
""")

# ---------------------------------------------------------------- docs to read cold
put("docs/export-queue/2026-12-01-design.md", """# 報表匯出改成排隊處理

## 要解決什麼
客戶按下「匯出」後，報表在同一個請求裡產生。資料多的客戶要等 30 秒以上，瀏覽器逾時，客戶只看到錯誤頁，不知道要不要再按一次。

## 做法
按下匯出後，系統只登記一筆工作，立刻回「處理中」。背景程式依登記順序產生報表，完成後在匯出紀錄頁顯示下載連結。

背景程式產生失敗時會自動重試，最多 3 次。三次都失敗，就在匯出紀錄頁標成「失敗」，客戶可以自己重新匯出。

![失敗三次後，匯出紀錄頁會標成失敗](diagrams/01-retry.png)

產生好的檔案先放熱桶，30 天後移到冷桶。從冷桶下載要先經過回溫，所以連結按下去不會馬上有檔案。背景資料見 [research.md](research.md)。

## 取捨
**選擇：一個背景程式依序處理。** 代價是前面有大報表時，後面的小報表要等。沒有選多個背景程式同時跑，因為報表資料庫撐不住。

## 上線
先開給 5 個客戶，觀察一週。觀察期看 P2 的比例，超過門檻就關掉開關，退回原本的做法。

| 項目 | 數值 |
|---|---|
| 重試次數上限 | 5 |
| 檔案保留 | 180 天 |
| 每位客戶同時排隊的工作 | 3 |
""")
put("docs/export-queue/research.md", """# 研究：報表匯出

- 熱桶：GCS Standard，下載立即可用。冷桶：GCS Archive bucket；我們的下載服務會先把檔案複製回 Standard，約 2 分鐘，這一步叫回溫。
- P2：匯出工作從登記到完成超過 10 分鐘。門檻是當天工作數的 5%。
- 報表資料庫同時跑 2 份大報表時，CPU 到 95%。
""")
LOCK_DOC = """# 連續輸錯密碼就暫時鎖住帳號

## 要解決什麼
現在密碼可以無限次嘗試。上個月有 3 個帳號被人用程式猜中密碼。

## 做法
同一個帳號連續輸錯 5 次（中間沒有登入成功；相隔多久都算），從第 5 次起鎖住 15 分鐘。鎖住期間再輸錯不計次，也不延長。鎖住期間就算密碼正確也不能登入，登入頁顯示「帳號已暫時鎖住，請 15 分鐘後再試」。

帳號資料表加兩個新欄位：輸錯次數、鎖到幾點。登入成功，或過了鎖定時間後的下一次登入，兩個欄位都清空。

## 取捨
**選擇：以帳號計算次數，不以來源 IP 計算。** 攻擊者換 IP 很容易，換目標帳號就得重頭猜。代價是有人可以故意輸錯，把別人的帳號鎖住 15 分鐘；我們接受，因為時間短，而且客服可以在後台按「解鎖」按鈕，立即清空這兩個欄位。這個按鈕是這次新做的。

## 上線
一次對所有帳號開啟。需要退回時，關掉後台的「登入鎖定」開關（也是這次新做的）：不再計次，已經鎖住的帳號也立刻能登入，兩個欄位全部清空。
"""
if "--revision" in sys.argv:
    LOCK_DOC = LOCK_DOC.replace("從第 5 次起鎖住 15 分鐘", "從第 5 次起鎖住 30 分鐘（原本 15 分鐘，資安組要求加長）")
put("docs/login-lock/2026-12-02-design.md", LOCK_DOC)


# ---------------------------------------------------------------- figure: 5x7 bitmap text, no image library
FONT = {
    "A": "0E11111F111111", "B": "1E11111E11111E", "C": "0E11101010110E", "D": "1E11111111111E",
    "E": "1F10101E10101F", "F": "1F10101E101010", "G": "0E11101711110F", "H": "1111111F111111",
    "I": "0E04040404040E", "J": "0702020202120C", "K": "11121418141211", "L": "1010101010101F",
    "M": "111B1515111111", "N": "11191513111111", "O": "0E11111111110E", "P": "1E11111E101010",
    "Q": "0E11111115120D", "R": "1E11111E141211", "S": "0F10100E01011E", "T": "1F040404040404",
    "U": "1111111111110E", "V": "11111111110A04", "W": "11111115151B11", "X": "11110A040A1111",
    "Y": "11110A04040404", "Z": "1F01020408101F", "1": "040C040404040E", "2": "0E11010204081F",
    "3": "1F02040201110E", " ": "00000000000000", ">": "08040201020408",
}
W, H, S = 900, 220, 3
px = [bytearray([255] * W) for _ in range(H)]


def rect(x, y, w, h):
    for i in range(x, x + w):
        for t in (0, 1):
            px[y + t][i] = px[y + h - 1 - t][i] = 0
    for j in range(y, y + h):
        for t in (0, 1):
            px[j][x + t] = px[j][x + w - 1 - t] = 0


def text(x, y, s):
    for ch in s:
        rows = bytes.fromhex(FONT[ch])
        for r, bits in enumerate(rows):
            for c in range(5):
                if bits >> (4 - c) & 1:
                    for dy in range(S):
                        for dx in range(S):
                            px[y + r * S + dy][x + c * S + dx] = 0
        x += 6 * S


def arrow(x1, x2, y):
    for i in range(x1, x2):
        px[y][i] = px[y + 1][i] = 0
    for k in range(9):
        px[y - k][x2 - k] = px[y + 1 + k][x2 - k] = 0


for x, label in ((20, "JOB FAILS"), (250, "TRY AGAIN"), (480, "FAILS 3 X"), (710, "DROP JOB")):
    rect(x, 80, 180, 60)
    text(x + 10, 100, label)
for x in (200, 430, 660):
    arrow(x + 2, x + 48, 110)


def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 0, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(b"".join(b"\0" + bytes(r) for r in px))) + chunk(b"IEND", b"")
fig = ROOT / "docs/export-queue/diagrams/01-retry.png"
fig.parent.mkdir(parents=True)
fig.write_bytes(png)


def git(*args):
    subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True)


git("init", "-q", "-b", "main")
git("config", "user.email", "fixture@example.com")
git("config", "user.name", "fixture")
git("add", "-A")
git("commit", "-qm", "chore: billing service with plans and design docs")
r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd=ROOT, capture_output=True, text=True)
print("tests:", r.stderr.strip().splitlines()[-1])
print("ready:", ROOT)
