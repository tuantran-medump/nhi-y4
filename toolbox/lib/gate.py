"""Connection settings for a running OpenAI-compatible VLM gate."""
import os
from urllib.parse import urlsplit

from lib import common, vlm


def endpoint(config):
    url = (os.environ.get("GATE_URL") or config.get("gate_url") or "").strip().rstrip("/")
    parsed = urlsplit(url)
    if (parsed.scheme not in {"http", "https"} or not parsed.hostname
            or parsed.username is not None or parsed.query or parsed.fragment):
        raise ValueError("Đặt GATE_URL hoặc gate_url thành URL HTTP(S) của gate.")
    if parsed.path.endswith("/v1"):
        return url + "/chat/completions"
    if not parsed.path.endswith("/v1/chat/completions"):
        return url + "/v1/chat/completions"
    return url


class Gate(vlm.Server):
    """Reuse VLM requests with a server whose lifecycle is managed separately."""
    def __init__(self, cfg, log_path=None):
        self.url = endpoint(common.load_config())

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False
