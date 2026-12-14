# PostgreSQL
Last checked: 2026-12-07
Official sources:
- https://www.postgresql.org/docs/current/tutorial-arch.html
- https://www.postgresql.org/docs/current/tutorial-accessdb.html
- https://www.postgresql.org/docs/current/tutorial-table.html
- https://www.postgresql.org/docs/current/tutorial-populate.html
- https://www.postgresql.org/docs/current/tutorial-select.html
- https://www.postgresql.org/docs/current/sql-copy.html
- https://www.postgresql.org/docs/current/ddl-alter.html
- https://www.postgresql.org/docs/current/auth-pg-hba-conf.html
- https://www.postgresql.org/docs/current/ddl-priv.html
- https://www.postgresql.org/docs/current/sql-dropdatabase.html
- https://www.postgresql.org/docs/current/backup.html
- https://www.sqlite.org/whentouse.html

User problem = Centralize customer and order data for apps or staff to query and update.
Prerequisites = Use a reachable server, database, and authorized identity. Use psql for a CLI check.
Good fit = Multiple applications or people who need different permissions on shared data.
Simpler option = Consider SQLite with app and data on the same machine, few concurrent writers, and less than one TB. Use CSV for a small set of orders edited by one person.
Maintenance and risks = Operate the service and back it up. Check existing rows before converting column types or adding constraints.
Risk categories = Data structure or migration, service dependencies, connection authentication and database roles, and irreversible database removal.
Verification = With psql and a writable test database, create a table, INSERT ok, and SELECT it back.
