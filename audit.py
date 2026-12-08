import argparse
import hashlib
import json
from pathlib import Path

def snapshot(root):
    root = Path(root)
    if not root.is_dir() or root.is_symlink():
        raise ValueError("Expected a real directory")
    result = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Symlink not supported: {path}")
        if path.is_dir():
            continue
        if not path.is_file():
            raise ValueError(f"Not a regular file: {path}")
        with path.open("rb") as stream:
            digest = hashlib.sha256()
            for chunk in iter(lambda: stream.read(65536), b""):
                digest.update(chunk)
        result[path.relative_to(root).as_posix()] = digest.hexdigest()
    return result

def compare(expected, actual):
    return {"missing": sorted(expected.keys()-actual.keys()),
            "extra": sorted(actual.keys()-expected.keys()),
            "changed": sorted(k for k in expected.keys() & actual.keys()
                              if expected[k] != actual[k])}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["create", "verify"])
    parser.add_argument("directory", type=Path)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        if args.manifest.resolve().is_relative_to(args.directory.resolve()):
            raise ValueError("Keep manifest outside artifact directory")
        actual = snapshot(args.directory)
        if args.mode == "create":
            with args.manifest.open("x") as stream:
                json.dump(actual, stream, indent=2, sort_keys=True)
            return 0
        expected = json.loads(args.manifest.read_text())
        if not isinstance(expected, dict) or any(not isinstance(v, str) for v in expected.values()):
            raise ValueError("Invalid manifest")
        report = compare(expected, actual)
        print(json.dumps(report, indent=2))
        return int(any(report.values()))
    except (OSError, ValueError) as exc:
        parser.exit(2, f"Error: {exc}\n")

if __name__ == "__main__":
    raise SystemExit(main())
