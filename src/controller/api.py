import datetime as dt
from py4web import action, request, HTTP
from ..common import db, session

# -------- helpers --------

def _resolve_instrument(value: str) -> int:
    # try primary_id / ticker
    q = ((db.instrument.primary_id == value) | (db.instrument.ticker == value))
    row = db(q).select(db.instrument.id).first()
    if row:
        return row.id
    # fallback via id_map
    q2 = (db.instrument_id_map.value == value)
    row2 = db(q2).select(db.instrument_id_map.instrument_id).first()
    if row2:
        return row2.instrument_id
    raise HTTP(404, f"Instrument not found: {value}")

def _resolve_source(code: str) -> int:
    row = db(db.source.code == code).select(db.source.id).first()
    if not row:
        raise HTTP(400, f"Unknown source: {code}")
    return row.id

def _parse_dt(s: str):
    # Accept '...Z' or offset; store naive UTC (py4web/PyDAL stores tz-naive)
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).replace(tzinfo=None)

# -------- ingestion --------

@action("api/v1/ingest/eod", method=["POST"])
def ingest_eod():
    rows = request.json
    if not rows or not isinstance(rows, list):
        raise HTTP(400, "Body must be a JSON list")

    ok = 0
    for r in rows:
        ins_id = _resolve_instrument(r["instrument"])
        src_id = _resolve_source(r["source"])
        rec = dict(
            instrument_id=ins_id,
            price_date=r["date"],  # 'YYYY-MM-DD'
            open=r.get("open"), high=r.get("high"), low=r.get("low"), close=r.get("close"),
            vwap=r.get("vwap"), volume=r.get("volume"), turnover=r.get("turnover"),
            source_id=src_id, tz_source=r.get("tz", "UTC")
        )
        try:
            db.eq_eod.update_or_insert(
                (db.eq_eod.instrument_id == rec["instrument_id"]) &
                (db.eq_eod.price_date == rec["price_date"]) &
                (db.eq_eod.source_id == rec["source_id"]),
                **rec
            )
            ok += 1
        except Exception as e:
            db.ingest_log.insert(source_id=src_id, payload=rec, status="ERROR", message=str(e))
    db.commit()
    return dict(ok=True, upserted=ok)

@action("api/v1/ingest/intraday", method=["POST"])
def ingest_intraday():
    rows = request.json
    if not rows or not isinstance(rows, list):
        raise HTTP(400, "Body must be a JSON list")

    ok = 0
    for r in rows:
        ins_id = _resolve_instrument(r["instrument"])
        src_id = _resolve_source(r["source"])
        rec = dict(
            instrument_id=ins_id,
            ts=_parse_dt(r["ts"]),
            open=r.get("open"), high=r.get("high"), low=r.get("low"), last=r.get("last"),
            bid=r.get("bid"), ask=r.get("ask"),
            bid_size=r.get("bid_size"), ask_size=r.get("ask_size"),
            volume=r.get("volume"), turnover=r.get("turnover"),
            source_id=src_id, tz_source=r.get("tz", "UTC")
        )
        try:
            db.eq_intra.update_or_insert(
                (db.eq_intra.instrument_id == rec["instrument_id"]) &
                (db.eq_intra.ts == rec["ts"]) &
                (db.eq_intra.source_id == rec["source_id"]),
                **rec
            )
            ok += 1
        except Exception as e:
            db.ingest_log.insert(source_id=src_id, payload=rec, status="ERROR", message=str(e))
    db.commit()
    return dict(ok=True, upserted=ok)

# -------- retrieval --------

@action("api/v1/prices/eod", method=["GET"])
def get_eod():
    instrument = request.params.get("instrument")
    if not instrument:
        raise HTTP(400, "instrument is required")
    ins_id = _resolve_instrument(instrument)

    d_from = request.params.get("from")
    d_to = request.params.get("to")
    src = request.params.get("source")
    limit = int(request.params.get("limit", 5000))

    q = (db.eq_eod.instrument_id == ins_id)
    if d_from: q &= (db.eq_eod.price_date >= d_from)
    if d_to:   q &= (db.eq_eod.price_date <= d_to)
    if src:    q &= (db.eq_eod.source_id == _resolve_source(src))

    rows = db(q).select(orderby=db.eq_eod.price_date, limitby=(0, limit))
    return dict(
        instrument_id=ins_id,
        rows=[dict(date=r.price_date, open=r.open, high=r.high, low=r.low, close=r.close,
                   vwap=r.vwap, volume=r.volume, turnover=r.turnover) for r in rows]
    )

@action("api/v1/prices/intraday", method=["GET"])
def get_intraday():
    instrument = request.params.get("instrument")
    if not instrument:
        raise HTTP(400, "instrument is required")
    ins_id = _resolve_instrument(instrument)

    t_from = request.params.get("from")
    t_to = request.params.get("to")
    src = request.params.get("source")
    limit = int(request.params.get("limit", 10000))

    q = (db.eq_intra.instrument_id == ins_id)
    if t_from: q &= (db.eq_intra.ts >= _parse_dt(t_from))
    if t_to:   q &= (db.eq_intra.ts <= _parse_dt(t_to))
    if src:    q &= (db.eq_intra.source_id == _resolve_source(src))

    rows = db(q).select(orderby=db.eq_intra.ts, limitby=(0, limit))
    return dict(
        instrument_id=ins_id,
        rows=[dict(ts=r.ts, open=r.open, high=r.high, low=r.low, last=r.last,
                   bid=r.bid, ask=r.ask, bid_size=r.bid_size, ask_size=r.ask_size,
                   volume=r.volume, turnover=r.turnover) for r in rows]
    )
