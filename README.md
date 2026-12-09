# Firmware Control Evidence Audit

AI-assisted defensive portfolio demo. It uses fictional data; it does not claim workplace experience or production deployment.

## Demo output

![Terminal output from the extended firmware-control-evidence-audit example](docs/terminal-preview.png)

Captured from the extended synthetic fixture. The [full JSON output](verification/extended.output.json) is clickable and copyable.

## What it does

Reconciles required platform control declarations against synthetic observations. Missing evidence and contradictory observations are unknown, not pass or mismatch.

## Run and test

Requires Python 3.8 or newer. No third-party dependencies or network access.

```sh
python3 main.py examples/demo.json
python3 -m unittest -v
```

The CLI reads one UTF-8 JSON file and prints a deterministic JSON report. Invalid or unreadable input exits with a diagnostic. Review `examples/demo.json` for the input layout. Findings are returned as data and do not on their own indicate CLI failure.

## Limits

An evidence identifier is merely a label. The tool does not verify provenance, hardware state, or firmware behavior.

## Extended scenario

```sh
python3 main.py examples/extended.json
```

In extended mode, evidence goes through incoming, excluded/admissible, and control-decision states. Admissibility requires the expected subject, a trusted issuer, a caller-reported external verification result, a Boolean observation, and a fixed time window. Admissible conflicts are UNKNOWN even when one value has more reports. Quorum counts distinct issuer labels, not record count. MISMATCH requires a sufficient, uncontested observation different from policy; UNKNOWN never implies failure.

Indexing controls takes O(R), and stable report sorting takes O(R log R + C log C) for R records and C controls. Memory is O(R + C). The clock is explicitly supplied for reproducible tests. Issuer labels alone do not establish real-world independence. This project does not verify signatures or claim that any signed evidence was obtained; its external verification flags are fictional inputs.

## Reproduce the results

Run `python3 main.py examples/extended.json` to replay the extended case. Compare the output with [the captured result](verification/extended.output.json). Run `python3 verification/replay.py` to verify both fixtures against the captured output. The [verification record](verification/result.json) records fixture and output hashes.
