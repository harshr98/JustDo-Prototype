"""Entry point for the JustDo browser app."""

from __future__ import annotations

import os
import threading
import webbrowser

from justdo_app import create_app

app = create_app()

if __name__ == "__main__":
    host = os.environ.get("JUSTDO_HOST", "127.0.0.1")
    port = int(os.environ.get("JUSTDO_PORT", "5000"))
    url = f"http://{host}:{port}"

    if os.environ.get("JUSTDO_OPEN_BROWSER", "0") == "1":
        threading.Timer(1.5, lambda: webbrowser.open(url)).start()

    app.run(
        host=host,
        port=port,
        debug=os.environ.get("JUSTDO_DEBUG", "0") == "1",
    )
