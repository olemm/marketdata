from py4web import DAL, Field, Session, Cache #, Translator
#from py4web.utils.security import TagPolicy

# ---- database ----
# PostgreSQL: "postgres://user:password@host:port/eqdb"
# TimescaleDB uses the same URI.

from . import settings

db = DAL("postgres://qralemaster:qazqwe123@localhost/eqdb", 
         pool_size=10, migrate=True, folder=settings.DB_FOLDER)

# ---- sessions, cache, i18n (defaults are fine for admin pages) ----
session = Session(secret="change-me")
cache = Cache(size=1000)
#T = Translator("en")
#policy = TagPolicy()

# Translator to be installed later