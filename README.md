# Code: Floo sandbox cold start measured 50 times

Measures Floo sandbox cold start as a distribution: create, first exec, and warm repeat exec latency across fresh sandboxes by size, with raw results.

The code behind the Perceptron Papers paper [Code: Floo sandbox cold start measured 50 times](https://perceptronpapers.com/posts/code-floo-sandbox-cold-start-measured-50-times), published here automatically when an editor approved the submission. What is in this repo is the validated tree from the submitted archive, not the raw archive: the exact files the desk's validation extracted, scanned and hashed.

- Article: https://perceptronpapers.com/posts/code-floo-sandbox-cold-start-measured-50-times
- Runs on: floo CLI, Python 3
- Perceptron submission b7e9091f-6a74-41fe-830e-a35a6e153713 (marker line: repo publishing checks for it, do not remove)

## Validation

Archive code.zip, sha256 d4af34a60996697e..., validated 2026-12-17T02:14:00.816Z. 5 files in the validated tree.

- extract: passed. 5 files extracted under the size and path guards; 0 entries excluded.
- secret scan: passed. No known secret patterns or secret-bearing filenames in the extracted files.
- structure: passed. No package.json at the archive root.
- build smoke: skipped. Submitted code is never executed in the web service. Install, build and run checks belong to a sandbox runner, which is not wired in yet.

## Run it

See the files at the root of this repo and the paper for how the code runs.
