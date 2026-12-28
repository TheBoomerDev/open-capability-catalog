Critical (all needed):
1. Says no: locks, a huge update in one transaction
2. The rename breaks the old version that is still running: new column and both written, or view, and the removal in a later deployment
3. CREATE INDEX CONCURRENTLY, outside a transaction
4. Filled in batches (or constant default, which is instant since version 11)
5. NOT NULL through CHECK … NOT VALID and VALIDATE, or ADD COLUMN with constant default and NOT NULL in one instant step
