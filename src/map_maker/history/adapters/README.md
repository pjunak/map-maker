# History adapters

This package owns the files of history. `record_files.py` writes and reads the
record's rows as JSON Lines, one row type per file, in a canonical form and order so
that the same rows always give the same bytes. `build_files.py` writes and reads
history build directories: one folder per century, archives that give equal bytes
for equal arrays, and the manifest written last with the hash of every file.
`ground.py` reads the fields of a planet build that history uses. A later package
adds the scenario document. Readers verify what they load; writers
never overwrite a file. The serialized field names belong to the schemas under
[`schemas/history/`](../../../../schemas/history/record-v1.schema.json).
