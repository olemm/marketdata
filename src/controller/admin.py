from py4web import action
from py4web.utils.grid import Grid, GridClassStyleBulma
from ..common import db, session
from py4web.utils.form import FormStyleBulma



@action("admin/exchanges", method=['GET','POST'])
@action("admin/exchanges/<path:path>", method=['GET','POST'])
@action.uses("grid.html", db, session)
def exchanges(path=None):
    
    grid = Grid(
        query=(db.exchange), 
        columns = [db.exchange.country, db.exchange.name], 
        create=True, editable=True, deletable=True, details=True, 
        rows_per_page=25, 
        formstyle=FormStyleBulma,
        grid_class_style=GridClassStyleBulma,)
    return dict(grid=grid)


@action("admin/instruments", method=['GET','POST'])
@action("admin/instruments/<path:path>")
@action.uses("grid.html", db, session)
def instruments(path=None):
    grid = Grid(
        query=(db.instrument), 
        create=True, editable=True, deletable=False, details=True, 
        rows_per_page=25,
        formstyle=FormStyleBulma,
        grid_class_style=GridClassStyleBulma,
        fields=[db.instrument.primary_id, db.instrument.ticker, db.instrument.name,
                db.instrument.exchange_mic, db.instrument.currency, db.instrument.lot_size]
    )
    return dict(grid=grid)


@action("admin/sources", method=['GET','POST'])
@action("admin/sources/<path:path>")
@action.uses("grid.html", db, session)
def sources(path=None):
    grid = Grid(
        path,
        query=(db.source.id), 
        create=True, editable=True, deletable=False, details=True, rows_per_page=25, 
        formstyle=FormStyleBulma,
        grid_class_style=GridClassStyleBulma,)
    return dict(grid=grid)

@action("admin/corp_actions", method=['GET','POST'])
@action("admin/corp_actions/<path:path>")
@action.uses("grid.html", db, session)
def corp_actions(path=None):
    grid = Grid(
        path,
        query=(db.corporate_action.id), 
        create=True, editable=True, deletable=False, details=True, rows_per_page=25, 
        formstyle=FormStyleBulma,
        grid_class_style=GridClassStyleBulma,)
    return dict(grid=grid)


@action("admin/eod", method=['GET','POST'])
@action("admin/eod/<path:path>")
@action.uses("grid.html", db, session)
def eod(path=None):
    grid = Grid(
        path, 
        query=(db.eq_eod),
        orderby=~db.eq_eod.price_date,
        create=False, editable=True, deletable=True, details=True, rows_per_page=50,
        formstyle=FormStyleBulma,
        grid_class_style=GridClassStyleBulma,
    )
    return dict(grid=grid)

@action("admin/intraday", method=['GET','POST'])
@action("admin/intraday/<path:path>")
@action.uses("grid.html", db, session)
def intraday(path=None):
    grid = Grid(
        path,
        query=(db.eq_intra.id),
        orderby=~db.eq_intra.ts,
        create=False, editable=False, deletable=True, details=True, rows_per_page=100,
        formstyle=FormStyleBulma,
        grid_class_style=GridClassStyleBulma,
        
)
    return dict(grid=grid)
