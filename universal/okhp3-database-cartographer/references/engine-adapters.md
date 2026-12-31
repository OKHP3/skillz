# Engine Adapters

Verified survey of Python tooling per database flavor. Re-check maintenance status periodically -- library health changes; don't treat this table as permanently current.

## The 80% case: SQLAlchemy-reflectable engines

| Engine | Driver | Notes |
|---|---|---|
| Postgres | `psycopg` (v3) | Default choice, actively maintained |
| MySQL/MariaDB | `PyMySQL` | Pure Python, lightest install; `mysql-connector-python` (Oracle-official) is the alternative |
| MS SQL Server | `pyodbc` | Prefer over `pymssql` -- that project was announced discontinued, then revived by a new maintainer; treat as second-choice, not primary |
| SQLite | stdlib `sqlite3` | No extra driver needed |
| Oracle | `oracledb` (formerly `cx_Oracle`) | Oracle-official |

One code path covers all five:

```python
from sqlalchemy import create_engine, inspect

engine = create_engine(connection_string)  # dialect-specific string, driver above
inspector = inspect(engine)

for table_name in inspector.get_table_names():
    columns = inspector.get_columns(table_name)
    pk = inspector.get_pk_constraint(table_name)
    fks = inspector.get_foreign_keys(table_name)
    indexes = inspector.get_indexes(table_name)
    try:
        unique_constraints = inspector.get_unique_constraints(table_name)
    except NotImplementedError:  # MSSQL: get_indexes() already lists them as unique indexes
        unique_constraints = []
```

These calls also feed `infer_cardinality()` in `scripts/schema_to_mermaid.py` (v1.1.0), so relationship cardinality needs no extra query. For each foreign key, with its `constrained_columns` as one set:

- `fk_nullable`: true when any of those columns is nullable. One empty column is enough to switch the check off. The exception is a Postgres key declared `MATCH FULL` (`options["match"]`), which is true only when all of them are nullable.
- `fk_unique`: true when a whole key lies inside the set, whether that key is the primary key (`pk["constrained_columns"]`), a unique constraint (`column_names`) or an index with `unique` set (`column_names`). A column that only appears in a wider key, such as one half of `UNIQUE (a, b)`, allows many children. Skip a unique index that has a filter (`postgresql_where`, `mssql_where` or `sqlite_where` in its `dialect_options`), because it doesn't cover every row. Skip one with `None` among its `column_names` too: that stands for an expression, so the named columns alone aren't unique.
- `identifying` (optional): true when every column of the set is in the primary key.
- `from` is `referred_table`, the parent. `to` is the table you asked about, the child.

See `references/mermaid-handoff.md` and `references/competitive-landscape.md`.

Use `sqlacodegen` (actively maintained) instead of hand-walking the inspector when the deliverable should include generated ORM model code (`declarative`, `dataclasses`, `sqlmodels`, or plain `tables` output styles) rather than just an inventory.

### Beyond generic reflection

`inspect()` gives structure, not everything a DBA would want. For column comments, engine/charset info, and extended properties, query the engine's own metadata layer directly:

- **MySQL/Postgres/MSSQL:** `INFORMATION_SCHEMA.COLUMNS`, `.KEY_COLUMN_USAGE`, `.TABLE_CONSTRAINTS`
- **MSSQL specifically:** `sys.tables`, `sys.columns`, `sys.foreign_keys`, `sys.indexes`, and extended properties for descriptions -- SQLAlchemy reflection doesn't surface these

## The Access case (fragile -- say so)

No clean cross-platform pure-Python option exists.

- **Windows:** `pyodbc` + the Microsoft Access Database Engine ODBC driver, or COM/DAO automation (`win32com.client`) if Access itself is installed. COM/DAO is the more complete option when available -- it can read linked-table metadata that ODBC sometimes can't.
- **Linux/Mac:** `mdbtools` provides an ODBC driver and CLI tools (`mdb-schema`, `mdb-tables`), but has open reliability/driver-registration issues. Workable, not polished.
- Either way: DAO/COM can typically read linked-table *metadata* without being able to open the *records* behind an external linked table (e.g., an Access shell linked to SharePoint lists) -- don't assume schema-level access implies row-level access.

## Deferred: Firestore/NoSQL

Schemaless by design -- there is no schema to reflect, only documents to sample. No mature, actively-maintained Python library does this well; the one exploratory project found in research (`firestore-schema-visualizer`) is explicitly non-production. If this becomes a real need, it requires original code: `firebase-admin` + a document-sampling routine (walk N documents per collection, infer field name/type/optionality/frequency) -- not a dependency to adopt. Out of scope for v1.

## Non-Python alternatives worth knowing about, not using here

SchemaSpy and SchemaCrawler (both Java, both actively maintained) do a similar job -- live DB connection to rich HTML documentation and diagrams -- across most JDBC-supported engines. Mentioned for awareness; this skill stays Python-native by design so it composes cleanly with the rest of the OKHP3 skill catalog.
