from datetime import datetime
import pytz
from py4web import Field
from pydal.validators import IS_IN_DB
from ..common import db

# ----------- timexzones ---------------

tz = pytz.timezone("Europe/Oslo")


# ---------- Core dictionary tables ----------

# -------------------------------------------------------------------------
# Exchange table
# -------------------------------------------------------------------------
"""
Stores metadata for stock exchanges where instruments are traded.

Fields:
- mic (string, unique): Market Identifier Code (ISO 10383), e.g. "XOSL".
        https://www.iso20022.org/market-identifier-codes
- name (string): Full name of the exchange, e.g. "Oslo Stock Exchange".
- country (string, length=2): ISO-3166-1 alpha-2 country code, e.g. "NO".
- tz (string): IANA timezone identifier, e.g. "Europe/Oslo".

Usage:
- Provides normalized exchange data referenced by instruments.
- Ensures consistent mapping of instruments to their trading venue.
- Timezone information is critical for converting local timestamps
  (from feeds or APIs) into UTC before storing in the intraday/EOD tables.
"""


db.define_table(
    "exchange",
    Field("name", "string", notnull=True,
          label="Exchange name"),
    Field("country", "string", length=2, notnull=True),             # ISO-3166-1 alpha-2
    Field("mic", "string", label="Market Identifier Code",
          length=10, unique=True, notnull=True),   # e.g., XOSL
    Field("tz", "string", notnull=True,
          label="Timezone identifier"),                            # IANA tz, e.g., Europe/Oslo
    migrate=True
)

db.define_table(
    "source",
    Field("code", "string", length=16, unique=True, notnull=True),  # e.g., ose, netfonds
    Field("publisher", "string", length=32, notnull=True),          # your system / vendor id
    Field("contact", "string"),
    migrate=True
)

db.define_table(
    "instrument",
    Field("id_type", "string", length=8, default="ISIN"),
    Field("primary_id", "string", length=32, notnull=True, unique=True),  # e.g., ISIN
    Field("ticker", "string", length=32),
    Field("name", "string", notnull=True),
    Field("exchange_mic", "reference exchange", notnull=True,
          requires=IS_IN_DB(db, 'exchange.id', '%(name)s')),
    Field("currency", "string", length=3, notnull=True),            # ISO-4217
    Field("lot_size", "integer", default=1),
    migrate=True
)

db.define_table(
    "instrument_id_map",
    Field("instrument_id", "reference instrument", notnull=True),
    Field("id_type", "string", length=8),                           # ISIN/FIGI/TICKER/CUSIP/OTHER
    Field("value", "string", length=64, notnull=True),
    Field("is_primary", "boolean", default=False),
    migrate=True
)

db.define_table(
    "corporate_action",
    Field("instrument_id", "reference instrument", notnull=True),
    Field("action_type", "string", length=16, notnull=True),        # SPLIT, DIV, RIGHTS, etc.
    Field("ex_date", "date", notnull=True),
    Field("factor", "decimal(20,10)"),
    Field("cash_amount", "decimal(20,8)"),
    Field("currency", "string", length=3),
    Field("source_id", "reference source"),
    migrate=True
)

# ---------- Market data tables ----------

db.define_table(
    "eq_eod",
    Field("instrument_id", "reference instrument", notnull=True),
    Field("price_date", "date", notnull=True),
    Field("open", "decimal(20,8)"), Field("high", "decimal(20,8)"),
    Field("low", "decimal(20,8)"),  Field("close", "decimal(20,8)"),
    Field("vwap", "decimal(20,8)"),
    Field("volume", "bigint"),
    Field("turnover", "decimal(20,2)"),
    Field("source_id", "reference source", notnull=True),
    Field("ingested_at", "datetime", default=datetime.now(tz), notnull=True),
    Field("tz_source", "string", default="UTC"),
    migrate=True
)

db.define_table(
    "eq_intra",
    Field("instrument_id", "reference instrument", notnull=True),
    Field("ts", "datetime", notnull=True),                           # UTC
    Field("open", "decimal(20,8)"),
    Field("high", "decimal(20,8)"),
    Field("low", "decimal(20,8)"),
    Field("last", "decimal(20,8)"),
    Field("bid", "decimal(20,8)"),
    Field("ask", "decimal(20,8)"),
    Field("bid_size", "bigint"),
    Field("ask_size", "bigint"),
    Field("volume", "bigint"),
    Field("turnover", "decimal(20,2)"),
    Field("source_id", "reference source", notnull=True),
    Field("ingested_at", "datetime", default=datetime.now(tz), notnull=True),
    Field("tz_source", "string", default="UTC"),
    migrate=True
)

db.define_table(
    "ingest_log",
    Field("source_id", "reference source"),
    Field("payload", "json"),
    Field("received_at", "datetime", default=datetime.now(tz)),
    Field("status", "string", length=16),
    Field("message", "text"),
    migrate=True
)

# ---------- Helpful indexes / constraints (created once; safe if re-run) ----------
'''
db.executesql("""
CREATE UNIQUE INDEX IF NOT EXISTS uq_eod_key
ON eq_eod (instrument_id, price_date, source_id);
""")
db.executesql("""
CREATE INDEX IF NOT EXISTS ix_eod_instr_date
ON eq_eod (instrument_id, price_date);
""")
db.executesql("""
CREATE UNIQUE INDEX IF NOT EXISTS uq_intra_key
ON eq_intra (instrument_id, ts, source_id);
""")
db.executesql("""
CREATE INDEX IF NOT EXISTS ix_intra_instr_ts
ON eq_intra (instrument_id, ts);
""")
'''