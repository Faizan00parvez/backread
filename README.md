# Backread

Can the previous release still read an order created by its successor? Backread exercises that question using an isolated SQLite database per run. [Try the live checkout drill](https://faizan00parvez.github.io/backread/).

## Run a drill

Use Python 3.10 or later in the project directory. The checker uses the standard library.

```sh
python check.py example/replace.json
python check.py example/dual.json --report compatible.json
```

The first command should exit 1. The new writer replaced the integer price field with a nested amount. The second should exit 0. It retained the integer for the previous reader. With Docker Compose and the Python image available, run `docker compose run --rm checker example/dual.json`.

## Connect another application

Copy an example JSON contract and set its three command argument lists. Paths are relative to the contract directory. Each command runs in a separate process and receives the same temporary directory through the BACKREAD_STATE environment variable. Put disposable state there. Use trusted local contracts, as they execute commands with your account's permissions.

1. In baseline, initialize the store using the old release and check a known record.
2. In write, run the candidate against that store and commit a new record with a known value.
3. In rollback_read, run the old reader against the candidate's record and assert the expected value. Exit nonzero on mismatch.

The checker stops at the first failed command. Each command has a 30-second timeout. Reports include command output, exit code and elapsed time. Keep sensitive data out of shared reports. Rollback here means running the old application logic against surviving data. The drill covers the specific contract you supply.

## Rebuild the experience

Run `python build.py` from the full source checkout to execute both contracts and regenerate the self-contained replay and downloadable checker kit. The kit contains the checker, example contracts, Compose file and this guide. Open the HTML in a browser to operate the controls.
