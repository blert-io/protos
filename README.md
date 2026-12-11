# Blert protos

This repository contains the protobuf definitions used for communication between
various Blert services.

## Recording config

Entries in `recording_config.json` are kept sorted by ID, which CI enforces.
Run `tools/sort-recording-config.py` to sort the file after editing it.

To run the same check before every push, enable the repository's hooks:

```sh
git config core.hooksPath .githooks
```
