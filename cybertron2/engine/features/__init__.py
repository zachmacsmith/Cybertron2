"""The engine's features (DA-23): one folder each, holding a feature's records and their owner (its state), its behaviour, rows,
hooks and manifest. Whether a feature can be switched off is said by its manifest and checked by the unplug test, not by where it
sits. Empty on purpose: importing one feature must not import the others."""
