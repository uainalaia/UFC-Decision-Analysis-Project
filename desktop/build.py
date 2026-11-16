"""Build an isolated Windows bundle and a per-user installer."""

import argparse
import hashlib
import importlib.metadata
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from desktop.runtime import AUTHOR, RUNTIME_PACKAGES, VERSION  # noqa: E402

BUILD = ROOT / "tmp/desktop_build"
RESOURCES = BUILD / "resources"
OUTPUT = ROOT / "output/desktop"
TOOLS = ROOT / "tmp/desktop_build_tools"
BUNDLE = OUTPUT / "MMA Decision Lab"


def run(command):
    print("Running:", Path(str(command[0])).name, flush=True)
    environment = os.environ.copy()
    # Windows PowerShell 5 must discover its own modules, not inherit PowerShell 7's.
    for name in list(environment):
        if name.lower() == "psmodulepath":
            environment.pop(name)
    subprocess.run([str(part) for part in command], cwd=ROOT, env=environment, check=True)


def icon(destination):
    from PIL import Image, ImageDraw

    image = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((0, 0, 511, 511), radius=77, fill="#882A3A")
    points = [(128, 371), (128, 166), (256, 294), (384, 166), (384, 371)]
    draw.line(points, fill="white", width=38, joint="curve")
    image.save(
        destination,
        format="ICO",
        sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
    )


def stage():
    BUILD.mkdir(parents=True, exist_ok=True)
    if RESOURCES.exists():
        resolved = RESOURCES.resolve()
        if resolved.parent != BUILD.resolve() or resolved.name != "resources":
            raise ValueError("Unsafe build-resource cleanup target")
        shutil.rmtree(resolved)
    RESOURCES.mkdir()
    selected = []
    for directory in (
        "app",
        "src/mma_decision_lab",
        "docs",
        "reports/review_v2",
        "reports/audit_v2",
    ):
        selected += [
            p
            for p in (ROOT / directory).rglob("*")
            if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"
        ]
    selected += [
        ROOT / "README.md",
        ROOT / ".streamlit/config.toml",
        ROOT / "data/manifests/snapshot.json",
        ROOT / "models/baseline.json",
    ]
    manifest = json.loads((ROOT / "data/manifests/snapshot.json").read_text(encoding="utf-8"))
    selected += [ROOT / "data/raw" / entry["file"] for entry in manifest["files"]]
    selected += [p for p in (ROOT / "data/processed").glob("*") if p.is_file()]
    # Only the prepared baseline's required records belong in a fresh installation.
    # Prior user exports and analysis bundles stay on the development machine.
    selected += [
        ROOT / "reports/generated/calibration.csv",
        ROOT / "reports/generated/partitions.csv",
    ]
    selected += [ROOT / "output/pdf/MMA_Decision_Lab_Guia_Visual_de_Uso.pdf"]
    selected += [p for p in (ROOT / "output/pdf").rglob("README.md")]
    for path in sorted(set(selected)):
        if not path.is_file():
            raise FileNotFoundError(
                "Required desktop resource is missing: " + str(path.relative_to(ROOT))
            )
        destination = RESOURCES / path.relative_to(ROOT)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, destination)
    brand = RESOURCES / "desktop"
    brand.mkdir()
    icon(brand / "app.ico")
    (brand / "ACERCA_DE.txt").write_text(
        f"MMA Decision Lab\nVersión de escritorio {VERSION}\nCreado por {AUTHOR}\n\n"
        "Prototipo académico independiente para el análisis táctico de MMA.\n"
        "Los efectos tácticos son supuestos; consulta la metodología y la guía.\n"
        "No afiliado ni respaldado por UFC.\n\n"
        "El menú Ayuda incluye la guía visual en español.\n"
        "Datos, modelos y recursos se guardan para cada usuario de Windows.\n",
        encoding="utf-8",
    )
    licenses = brand / "third_party_licenses"
    records = []
    for distribution in importlib.metadata.distributions():
        name = distribution.metadata.get("Name", "unknown")
        if name.lower() in {"mma-decision-lab", "pyinstaller", "pyinstaller-hooks-contrib"}:
            continue
        copied = []
        for file in distribution.files or []:
            leaf = Path(str(file)).name.lower()
            if leaf.startswith(("license", "licence", "copying", "notice")):
                source = Path(distribution.locate_file(file))
                if source.is_file() and source.stat().st_size < 2_000_000:
                    destination = licenses / name / Path(str(file)).name
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(source, destination)
                    copied.append(destination.relative_to(RESOURCES).as_posix())
        if copied:
            records.append(
                {
                    "package": name,
                    "version": distribution.version,
                    "license_files": sorted(set(copied)),
                }
            )
    (brand / "third_party_licenses.json").write_text(
        json.dumps(records, indent=2), encoding="utf-8"
    )
    files = [
        {
            "path": path.relative_to(RESOURCES).as_posix(),
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
        for path in sorted(RESOURCES.rglob("*"))
        if path.is_file()
    ]
    (RESOURCES / "desktop_manifest.json").write_text(
        json.dumps({"version": VERSION, "author": AUTHOR, "files": files}, indent=2),
        encoding="utf-8",
    )
    print(f"Prepared {len(files)} resources", flush=True)


def freeze():
    if BUNDLE.exists() and (BUNDLE.is_symlink() or BUNDLE.resolve().parent != OUTPUT.resolve()):
        raise ValueError("Unsafe desktop bundle replacement target")
    spec = BUILD / "desktop.spec"
    spec.write_text(
        "from PyInstaller.utils.hooks import collect_all, collect_data_files, collect_submodules, copy_metadata\n"
        f"root = {str(ROOT)!r}\nresources = {str(RESOURCES)!r}\n"
        "st_data, st_bins, st_hidden = collect_all('streamlit')\n"
        "web_data, web_bins, web_hidden = collect_all('webview')\n"
        "data = st_data + web_data + collect_data_files('mma_decision_lab', include_py_files=True)\n"
        f"for package in {RUNTIME_PACKAGES!r}:\n"
        "    data += copy_metadata(package, recursive=True)\n"
        "data += [(resources, 'resources'), (resources + '/app', 'app')]\n"
        "data = [item for item in data if not item[0].endswith('direct_url.json') and '__pycache__' not in item[0]]\n"
        "hidden = st_hidden + [m for m in web_hidden if not any(p in m for p in ['.cocoa','.gtk','.qt','.cef','.android'])]\n"
        "hidden += collect_submodules('mma_decision_lab') + ['app.views','app.ui','app.context','app.resources','app.state','sklearn','scipy','plotly','webview.platforms.edgechromium']\n"
        "a = Analysis([root + '/desktop/launcher.py'], pathex=[root, root + '/src'], binaries=st_bins + web_bins, datas=data, hiddenimports=hidden, excludes=['IPython','notebook','jupyterlab','nbconvert','matplotlib','tkinter','PyQt5','PyQt6','PySide2','PySide6','torch','tensorflow','scipy.tests','pandas.tests','numpy.tests'])\n"
        "a.datas = [item for item in a.datas if '__pycache__' not in item[0] and not item[0].replace('\\\\', '/').startswith(('pyarrow/tests/', 'pyarrow/include/')) and not item[0].endswith(('.pyx', '.pxd', '.pdb')) and item[0].replace('\\\\', '/') != 'plotly/package_data/widgetbundle.js']\n"
        "pyz = PYZ(a.pure)\n"
        "exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='MMA Decision Lab', debug=False, strip=False, upx=False, console=False, icon=resources + '/desktop/app.ico', version=root + '/desktop/version_info.txt')\n"
        "coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='MMA Decision Lab')\n",
        encoding="utf-8",
    )
    run(
        [
            sys.executable,
            "-m",
            "PyInstaller",
            "--noconfirm",
            "--distpath",
            OUTPUT,
            "--workpath",
            BUILD / "pyinstaller",
            spec,
        ]
    )


def sign(path, thumbprint):
    run(
        [
            "powershell.exe",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            ROOT / "desktop/Sign-File.ps1",
            "-FilePath",
            path,
            "-Thumbprint",
            thumbprint,
        ]
    )


def installer(compiler, thumbprint):
    command = [
        compiler,
        "/Qp",
        "/DBundleDir=" + str(BUNDLE),
        "/DOutputFolder=" + str(OUTPUT),
        "/DVendorDir=" + str(TOOLS / "vendor"),
    ]
    if thumbprint:
        sign(BUNDLE / "MMA Decision Lab.exe", thumbprint)
        signer = f"powershell.exe -NoProfile -ExecutionPolicy Bypass -File $q{ROOT / 'desktop/Sign-File.ps1'}$q -FilePath $f -Thumbprint {thumbprint}"
        command += ["/DSignCommand=1", "/Sdesktop_sign=" + signer]
    run(command + [ROOT / "desktop/installer.iss"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--compiler", type=Path, default=TOOLS / "inno-6.7.3/tools/ISCC.exe")
    parser.add_argument("--certificate-thumbprint")
    parser.add_argument("--skip-freeze", action="store_true")
    args = parser.parse_args()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    if args.skip_freeze:
        if not (BUNDLE / "MMA Decision Lab.exe").is_file():
            raise FileNotFoundError("Build the desktop bundle first")
    else:
        stage()
        freeze()
    run(
        [
            sys.executable,
            ROOT / "desktop/verify_release.py",
            "--bundle",
            BUNDLE,
            "--report",
            OUTPUT / "privacy-verification.json",
        ]
    )
    installer(args.compiler, args.certificate_thumbprint)
    setup = OUTPUT / f"MMA-Decision-Lab-{VERSION}-Windows-x64-Setup.exe"
    (OUTPUT / "SHA256SUMS.txt").write_text(
        hashlib.sha256(setup.read_bytes()).hexdigest() + "  " + setup.name + "\n", encoding="ascii"
    )
    print("Installer ready:", setup.name, flush=True)


if __name__ == "__main__":
    main()
