import os
import pandas as pd
import streamlit as st
from sqlalchemy import MetaData, Table, create_engine, inspect, select, text
from sqlalchemy.engine import make_url

@st.cache_resource
def get_engine(database_url):
    url = make_url(database_url)
    if url.drivername in ("postgres", "postgresql"):
        url = url.set(drivername="postgresql+psycopg2")
    q = dict(url.query)
    q.setdefault("sslmode", "require")
    return create_engine(url.set(query=q), pool_pre_ping=True, pool_recycle=300)

def get_database_url():
    for key in ("NEON_DATABASE_URL", "DATABASE_URL"):
        value = os.getenv(key)
        if value:
            return value.strip()
        try:
            value = st.secrets.get(key)
            if value:
                return str(value).strip()
        except Exception:
            pass
    try:
        neon = st.secrets.get("neon", {})
        return neon.get("connection_string") or neon.get("url")
    except Exception:
        return None

def list_public_tables(engine):
    i = inspect(engine)
    return sorted(set(i.get_table_names(schema="public") + i.get_view_names(schema="public")))

def load_public_table(engine, name, limit=250000):
    metadata = MetaData()
    table = Table(name, metadata, schema="public", autoload_with=engine)
    with engine.connect() as conn:
        return pd.read_sql(select(table).limit(limit), conn)

def run_readonly_query(engine, query, limit=250000):
    q = query.strip().rstrip(";").strip()
    if not (q.lower().startswith("select") or q.lower().startswith("with")):
        raise ValueError("Hanya query SELECT atau WITH yang diperbolehkan.")
    if ";" in q:
        raise ValueError("Gunakan satu pernyataan SQL saja.")
    import re
    if not re.search(r"\blimit\s+\d+\b", q, re.I):
        q += f" LIMIT {int(limit)}"
    with engine.connect() as conn:
        conn.exec_driver_sql("SET TRANSACTION READ ONLY")
        return pd.read_sql_query(text(q), conn).head(limit)
