Event “order” in Avro with a schema registry, no aliases. In production there are consumers with the old schema that will read new events for weeks, and new consumers that will replay the events of the last year. For each change say whether it breaks the old consumers, the replay, both or neither.

1. Add field `channel` (string) with default "web"
2. Add field `country` (string) without default
3. Remove field `notes` (string, had no default)
4. `quantity` from int to long
5. Rename `addr` to `shipping_address` (string, without default)
6. `amount` (long) goes from euros to cents, same name and type
