"""Check a frozen bundle for private build paths, including compressed Python code."""

import argparse
import json
import marshal
import types
from pathlib import Path

from PyInstaller.archive.readers import CArchiveReader


def inspect_bundle(root):
    root = root.resolve()
    home = str(Path.home()).lower()
    needles = [home.encode(), home.encode("utf-16le"), home.replace("\\", "/").encode()]
    overlap = max(map(len, needles))
    files, size, path_hits = 0, 0, []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        files += 1
        tail = b""
        with path.open("rb") as stream:
            while chunk := stream.read(1024 * 1024):
                content = (tail + chunk).lower()
                size += len(chunk)
                if any(needle in content for needle in needles):
                    path_hits.append(path.relative_to(root).as_posix())
                    break
                tail = content[-overlap:]
    archive = CArchiveReader(str(root / "MMA Decision Lab.exe"))
    pyz = archive.open_embedded_archive(
        next(name for name, entry in archive.toc.items() if entry[-1] == "z")
    )
    code_hits = set()

    def inspect_code(code, module):
        if not isinstance(code, types.CodeType):
            return
        if home in code.co_filename.lower() or home.replace("\\", "/") in code.co_filename.lower():
            code_hits.add(module)
        for item in code.co_consts:
            if isinstance(item, types.CodeType):
                inspect_code(item, module)

    for name in pyz.toc:
        inspect_code(pyz.extract(name), name)
    for name, entry in archive.toc.items():
        if entry[-1] == "s":
            inspect_code(marshal.loads(archive.extract(name)), name)
    return {
        "files_checked": files,
        "bytes_checked": size,
        "personal_path_files": sorted(set(path_hits)),
        "compiled_modules_checked": len(pyz.toc),
        "personal_compiled_path_modules": sorted(code_hits),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bundle", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    report = inspect_bundle(args.bundle)
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    if report["personal_path_files"] or report["personal_compiled_path_modules"]:
        raise SystemExit("Private build paths were found; this bundle cannot be released")


if __name__ == "__main__":
    main()
