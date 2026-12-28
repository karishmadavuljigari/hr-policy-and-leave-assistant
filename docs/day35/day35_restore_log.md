\# Day 35 - Database Backup and Restore Log



Date: 28 December 2026

Project: HR Policy and Leave Assistant



\## 1. Backup details



Source database: hr\_assistant\_db

Backup file: backups/day35\_backup.dump

Backup size: 1,392,716 bytes

Docker volume: hr\_policy\_assistant\_data\_v1

Backup format: PostgreSQL custom format



\## 2. Backup validation



Archive validation: PASS

Archive entries: 118



\## 3. Restore test



Target database: hr\_assistant\_restore\_test

Restore completed without errors.

Restored tables: 14



\## 4. Data verification



Employees: Original 20, Restored 20

Policy documents: Original 12, Restored 12

Policy chunks: Original 173, Restored 173

Leave balances: Original 60, Restored 60

Leave requests: Original 13, Restored 13



\## 5. Final result



PASS - Database backup and restore verification completed.



The original database was not modified during the restore test.

