\# Day 35 - Git Rollback Rehearsal



Date: 28 December 2026

Project: HR Policy and Leave Assistant



\## 1. Current version



Branch: master

Current commit: 1168252

Description: Day 34 complete LLM cost controls and evaluation.



\## 2. Previous version



Rollback commit: 90a0a99

Description: Day 34 add LLM cost controls and batch evaluation.



\## 3. Rehearsal method



Created a separate Git worktree:

hr\_policy\_day35\_rollback



Used detached HEAD at commit 90a0a99.



Verified the rollback workspace using:

git log -1 --oneline



\## 4. Verification



Rollback workspace showed commit 90a0a99.

Original master remained at 1168252.

Original uncommitted working files remained present.



No reset, clean, or revert was performed on master.



\## 5. Result



PASS - Previous committed version successfully checked out

in an isolated worktree. Original project files preserved.



Note: This rehearsed code-version rollback, not a live

production deployment rollback.

