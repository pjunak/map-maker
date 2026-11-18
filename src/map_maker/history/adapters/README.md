# History adapters

This package owns the files of history: the record's rows as JSON Lines, the scenario
document, history build directories with their manifest written last, and the fields
of a planet build that history reads. Readers are bounded and verify what they load;
writers never overwrite an input and give the same bytes for the same rows. The
serialized field names belong to the schemas under
[`schemas/history/`](../../../../schemas/README.md). No adapter exists yet.
