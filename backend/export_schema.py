"""Writes schema.sql (MySQL CREATE TABLE statements) from the same table definitions."""
from sqlalchemy.dialects import mysql
from sqlalchemy.schema import CreateTable, CreateIndex
from app.database import metadata
from app import tables  # noqa: F401

out = ["CREATE DATABASE IF NOT EXISTS gram_panchayat CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;",
       "USE gram_panchayat;", ""]
for t in metadata.sorted_tables:
    out.append(str(CreateTable(t).compile(dialect=mysql.dialect())).strip() + ";")
    for ix in t.indexes:
        out.append(str(CreateIndex(ix).compile(dialect=mysql.dialect())).strip() + ";")
    out.append("")
open("schema.sql", "w", encoding="utf-8").write("\n".join(out))
print("schema.sql written,", len(metadata.sorted_tables), "tables")
