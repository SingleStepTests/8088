# 8088 test utilities

Run the examples from the repository root.

## MOO files

The [C99 reader and example program](https://github.com/dbalsom/moo/tree/main/c) in the MOO repository support both V2 and V3. Build `mootest` with zlib to read the archives directly. Use `-index=N` to select one test by its zero-based index or `-limit=N` to print the first N tests.

```sh
mootest -index=0 v2_binary/FA.MOO.gz
mootest -index=573 v3/acid88/acid88.MOO.gz
```

For conversion between JSON and MOO, use `json2moo.py` and `moo2json.py` from the [MOO repository](https://github.com/dbalsom/moo/tree/main/python).

## Compression

These scripts process the files directly inside the directory you supply. [`compress.py`](compress.py) skips `metadata.json`, `README.md` and `.gz` files. It keeps the original files and skips existing archives by default.

| Command                                           | Behavior                                                                             |
| ------------------------------------------------- | ------------------------------------------------------------------------------------ |
| `python tools/compress.py DIR`                    | Create missing gzip archives.                                                        |
| `python tools/compress.py DIR --force`            | Also replace existing archives after compression succeeds.                           |
| `python tools/compress.py DIR --remove`           | Delete originals only for archives created on this run. Skipped files stay in place. |
| `python tools/compress.py DIR --force --remove`   | Replace existing archives and remove each successfully compressed original.          |
| [`python tools/decompress.py DIR`](decompress.py) | Expand gzip files alongside the archives, replacing existing uncompressed files.     |

## JSON files

The [legacy JSON utilities](json/README.md) work with the V2 JSON test suites. To display a test directly from its archive, run

```sh
python tools/json/simple_viewer.py --file v2/FA.json.gz --index 0
```
