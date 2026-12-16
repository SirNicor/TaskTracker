import sys
from app.config import Config, ConfigError
from peewee import PostgresqlDatabase

try:
    cfg = Config.from_env()
except ConfigError as e:
    print("CONFIG ERROR:", e)
    sys.exit(1)

print("host:", cfg.postgres_host)
print("port:", cfg.postgres_port)
print("user:", cfg.postgres_user)
print("db:  ", cfg.postgres_db)
print("secret_len:", len(cfg.secret_key))

db = PostgresqlDatabase(
    cfg.postgres_db,
    user=cfg.postgres_user,
    password=cfg.postgres_password,
    host=cfg.postgres_host,
    port=cfg.postgres_port,
    connect_params={"connect_timeout": 5},
)

try:
    db.connect()
except Exception as e:
    print("CONNECT FAILED:", type(e).__name__, e)
    sys.exit(1)

print("CONNECT OK")
print(db.execute_sql("SELECT current_database(), current_user").fetchone())
print("tables (users, tasks):", db.execute_sql("SELECT to_regclass('public.users'), to_regclass('public.tasks')").fetchone())
db.close()