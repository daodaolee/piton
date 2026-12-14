# MySQL
Last checked: 2026-12-07
Official sources:
- https://dev.mysql.com/doc/refman/9.7/en/what-is-mysql.html
- https://dev.mysql.com/doc/refman/9.7/en/connecting-disconnecting.html
- https://dev.mysql.com/doc/refman/9.7/en/creating-tables.html
- https://dev.mysql.com/doc/refman/9.7/en/loading-tables.html
- https://dev.mysql.com/doc/refman/9.7/en/retrieving-data.html
- https://dev.mysql.com/doc/refman/9.7/en/load-data.html
- https://dev.mysql.com/doc/refman/9.7/en/alter-table.html
- https://dev.mysql.com/doc/refman/9.7/en/access-control.html
- https://dev.mysql.com/doc/refman/9.7/en/drop-database.html
- https://dev.mysql.com/doc/refman/9.7/en/backup-and-recovery.html
- https://www.sqlite.org/whentouse.html

User problem = Centralize business records such as inventory for applications or staff to read and update.
Prerequisites = Use a reachable server, database, and authorized account. Use mysql for a CLI check.
Good fit = Shared records that need account-specific read and write permissions.
Simpler option = Consider SQLite when app and data live on one machine, there are few concurrent writers, and data is under one TB. Use CSV for a small catalog edited by one person.
Maintenance and risks = Administer access and backups. Assess data effects before dropping or changing existing columns.
Risk categories = Data structure or migration, service dependencies, permissions and authentication, and irreversible database removal.
Verification = With mysql and a writable test database, create a table, INSERT ok, and SELECT it back.
