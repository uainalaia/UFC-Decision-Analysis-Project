"""Native WebView2 window with an owned, loopback-only Streamlit process."""

import argparse
import ctypes
import json
import logging
import os
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

if not getattr(sys, "frozen", False):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from desktop.runtime import (
    APP_NAME,
    AUTHOR,
    VERSION,
    available_port,
    prepare_workspace,
    resource_root,
    runtime_versions,
    user_data_root,
    verify_resources,
)


def serve(port, workspace):
    if not 1024 <= port <= 65535:
        raise ValueError("Invalid local port")
    os.environ["MMA_DECISION_LAB_ROOT"] = str(workspace)
    os.environ["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"
    os.chdir(workspace)
    for folder in (workspace, workspace / "src"):
        sys.path.insert(0, str(folder))
    from streamlit import config
    from streamlit.web import bootstrap

    options = {
        "global.developmentMode": False,
        "server.address": "127.0.0.1",
        "server.port": port,
        "server.headless": True,
        "server.fileWatcherType": "none",
        "server.enableStaticServing": True,
        "browser.gatherUsageStats": False,
        "client.toolbarMode": "minimal",
    }
    main_script = str(workspace / "app/main.py")
    config._main_script_path = main_script
    bootstrap.load_config_options(options)
    bootstrap.run(main_script, False, [], options)


def backend_command(port, workspace):
    prefix = (
        [sys.executable]
        if getattr(sys, "frozen", False)
        else [sys.executable, str(Path(__file__).resolve())]
    )
    return prefix + ["--serve", "--port", str(port), "--workspace", str(workspace)]


def stop_backend(process):
    if process is not None and process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=10)


def wait_for_backend(process, port, stopped, timeout=90):
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline and not stopped.is_set():
        if process.poll() is not None:
            raise RuntimeError("The local analysis process stopped during startup")
        try:
            with opener.open(f"http://127.0.0.1:{port}/_stcore/health", timeout=1) as response:
                if response.status == 200 and response.read().strip() == b"ok":
                    return True
        except (OSError, urllib.error.URLError):
            pass
        stopped.wait(0.2)
    if not stopped.is_set():
        raise TimeoutError("The local analysis process did not respond")
    return False


def desktop():
    import webview
    from webview.menu import Menu, MenuAction

    user_root = user_data_root()
    log_dir = user_root / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(filename=log_dir / "desktop.log", encoding="utf-8", level=logging.INFO)
    workspace = prepare_workspace()
    port = available_port()
    stopped = threading.Event()
    process_lock = threading.Lock()
    process = None
    log_handle = None

    def open_guide():
        os.startfile(str(workspace / "output/pdf/MMA_Decision_Lab_Guia_Visual_de_Uso.pdf"))

    def about():
        ctypes.windll.user32.MessageBoxW(
            None,
            f"{APP_NAME}\nVersión de escritorio {VERSION}\nCreado por {AUTHOR}\n\n"
            "Análisis táctico e investigación de MMA.\nIncluye la guía visual en español.\n\n"
            "Prototipo académico independiente; no afiliado a UFC.\nLos efectos tácticos son supuestos explícitos.",
            "Acerca de MMA Decision Lab",
            0x40,
        )

    def close():
        stopped.set()
        with process_lock:
            stop_backend(process)

    window = webview.create_window(
        APP_NAME,
        html=f"""<!doctype html><html lang="es"><meta charset="utf-8"><title>{APP_NAME}</title>
        <style>body{{margin:0;background:#F3F5F7;color:#172126;font:16px 'Segoe UI',sans-serif;
        display:grid;place-items:center;height:100vh}}main{{max-width:600px;padding:48px}}
        .mark{{background:#882A3A;color:white;border-radius:12px;width:64px;height:64px;
        display:grid;place-items:center;font-size:42px}}h1{{font-size:34px}}p{{line-height:1.6}}
        small{{color:#59656F}}.bar{{height:4px;background:#D8DEE3;overflow:hidden;border-radius:4px}}
        .bar:after{{content:'';display:block;width:35%;height:100%;background:#882A3A;
        animation:move 1.5s infinite ease-in-out}}@keyframes move{{to{{transform:translateX(300%)}}}}</style>
        <main><div class="mark">M</div><h1>MMA Decision Lab</h1><p>Preparando tu espacio de análisis…</p>
        <div class="bar"></div><p><small>Versión {VERSION} · Creado por {AUTHOR}</small></p></main></html>""",
        width=1360,
        height=900,
        min_size=(980, 700),
        background_color="#F3F5F7",
        text_select=True,
        zoomable=True,
    )
    window.events.closed += close
    window.events.loaded += lambda: logging.info(
        "Desktop view loaded: %s", window.get_current_url()
    )
    webview.settings["ALLOW_DOWNLOADS"] = True
    menus = [
        Menu(
            "Ayuda",
            [MenuAction("Guía visual en español", open_guide), MenuAction("Acerca de", about)],
        )
    ]

    def start_backend():
        nonlocal process, log_handle
        try:
            with process_lock:
                if stopped.is_set():
                    return
                log_handle = (log_dir / "analysis.log").open("ab")
                options = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}
                process = subprocess.Popen(
                    backend_command(port, workspace),
                    cwd=workspace,
                    stdout=log_handle,
                    stderr=subprocess.STDOUT,
                    **options,
                )
            logging.info("Analysis process %s started on local port %s", process.pid, port)
            if wait_for_backend(process, port, stopped):
                window.load_url(f"http://127.0.0.1:{port}/")
        except Exception:
            logging.exception("Desktop startup failed")
            if not stopped.is_set():
                ctypes.windll.user32.MessageBoxW(
                    None,
                    "No se pudo iniciar MMA Decision Lab. Revisa los registros en la carpeta "
                    "MMA Decision Lab de tus datos locales de Windows.",
                    APP_NAME,
                    0x10,
                )
                window.destroy()

    try:
        webview.start(
            start_backend,
            gui="edgechromium",
            debug=False,
            private_mode=True,
            menu=menus,
            icon=str(resource_root() / "desktop/app.ico"),
        )
    finally:
        close()
        if log_handle is not None:
            log_handle.close()


def main():
    if sys.stdout is None:
        log_dir = user_data_root() / "logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        sys.stdout = (log_dir / "python.log").open("a", encoding="utf-8")
        sys.stderr = sys.stdout
    parser = argparse.ArgumentParser(description=APP_NAME)
    parser.add_argument("--serve", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--port", type=int, default=0, help=argparse.SUPPRESS)
    parser.add_argument("--workspace", type=Path, help=argparse.SUPPRESS)
    parser.add_argument("--verify-package", type=Path, metavar="REPORT", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.verify_package:
        manifest = verify_resources(resource_root())
        import webview.platforms.edgechromium  # noqa: F401

        args.verify_package.write_text(
            json.dumps(
                {
                    "version": VERSION,
                    "author": AUTHOR,
                    "resources_verified": len(manifest["files"]),
                    "native_backend_imported": True,
                    "runtime_packages": runtime_versions(),
                },
                indent=2,
            ),
            encoding="utf-8",
        )
    elif args.serve:
        if args.workspace is None:
            args.workspace = prepare_workspace()
        serve(args.port, args.workspace.resolve())
    else:
        desktop()


if __name__ == "__main__":
    main()
