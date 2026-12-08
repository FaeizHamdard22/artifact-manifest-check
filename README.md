# Artifact Manifest Check

Build a checksum manifest in CI and verify the exact artifact tree before deployment. Detects missing, added and modified files, including nested paths. Rejects symlinks and special files. Python 3.9+, standard library only.

```sh
mkdir -p dist
printf 'release' > dist/app.txt
python3 audit.py create dist manifest.json
python3 audit.py verify dist manifest.json
python3 -m unittest -v
```

Exit codes: 0 success, 1 mismatch, 2 input or filesystem error. Keep the manifest outside the artifact directory and distribute it through a trusted channel. Checksums detect differences, not publisher identity. Use on a stable artifact tree, not files changing concurrently.
