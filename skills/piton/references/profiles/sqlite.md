# SQLite
Last checked: 2026-12-07
Official sources:
- https://www.sqlite.org/whentouse.html
- https://www.sqlite.org/serverless.html
- https://www.sqlite.org/cli.html
- https://www.sqlite.org/lang_altertable.html
- https://www.sqlite.org/lang_droptable.html

User problem = Store app data such as income and expenses in a local file.
Prerequisites = Integrate SQLite and provide local read and write access. Use sqlite3 for a CLI check.
Good fit = Apps close to their data with few concurrent writers.
Simpler option = Use a CSV and a spreadsheet for a small set of records with one editor.
Maintenance and risks = Writes to one database file are serialized. Some schema changes need a new table and a data copy.
Risk categories = Data structure or migration, SQLite library dependency, and irreversible deletion when dropping a table and committing.
Verification = Open a new probe.db with sqlite3, create a table, INSERT ok, reopen the database, and SELECT the record.
