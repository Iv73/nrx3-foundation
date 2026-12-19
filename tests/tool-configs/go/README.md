# Go lint configuration: proof fixtures

These fixtures prove `tool-configs/go/.golangci.yml`:

- `good/`: a small idiomatic module (HTTP handlers, a `database/sql` store, an enum with a switch, table-driven tests,
  a `main` with graceful shutdown). It must pass with **zero findings**, and `deadcode` must find nothing unreachable.
- `bad/`: one package per rule. Each folder must produce the findings listed in `bad/expected.txt`
  (`<folder> <linter> <text>`). A folder without a line there fails the check.
- `bad/ag16deadexport/`: a separate module whose exported `greet.Goodbye` is called only by a test. golangci-lint
  cannot see it (an exported name may be used elsewhere); `deadcode` must report it.

## Tools (versions verified)

| Tool          | Version                    | Install                                                                                             |
| ------------- | -------------------------- | --------------------------------------------------------------------------------------------------- |
| Go            | 1.27.1                     | <https://go.dev/dl/>                                                                                |
| golangci-lint | 2.13.2                     | `go install github.com/golangci/golangci-lint/v2/cmd/golangci-lint@v2.13.2` (or the release binary) |
| deadcode      | golang.org/x/tools v0.54.0 | `go install golang.org/x/tools/cmd/deadcode@v0.54.0`                                                |

The config uses format `version: "2"`; golangci-lint 1.x cannot read it. Check it with
`golangci-lint config verify -c tool-configs/go/.golangci.yml` (validates linter and revive rule names against the
schema).

## Run the check

From the kit root:

```sh
python tests/tool-configs/go/check.py
```

It prints `PASS` and exits 0 when the good set is clean and every expected bad finding is present. The first run
downloads `github.com/lib/pq` (the driver `good/cmd/shop` imports) into the Go module cache, and builds the lint
cache (about 40 s cold, 3 to 4 s warm per module).

The same checks by hand:

```sh
cd tests/tool-configs/go/good
golangci-lint run -c ../../../../tool-configs/go/.golangci.yml ./...   # expect "0 issues.", exit 0
deadcode ./...                                                       # expect no output

cd ../bad
golangci-lint run -c ../../../../tool-configs/go/.golangci.yml ./...   # expect the findings of expected.txt, exit 1

cd ag16deadexport
deadcode ./...                                                       # expect "unreachable func: Goodbye"
```

`deadcode` always exits 0; a non-empty output is the finding.

## Notes

- `bad/go01gofmt/bad.go` is unformatted on purpose, and `bad/ag27nolint/bad.go` holds suppressions without a reason on
  purpose. Do not run `gofmt -w` on `bad/`.
- `.go` files must be checked out with LF line endings (the kit's `.gitattributes` does it): `gofmt` reports every
  CRLF file as unformatted.
