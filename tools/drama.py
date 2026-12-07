"""Support for Drama 3 scripts and Drama Studio's loopback API."""

import hashlib
import http.client
import json
import os
import re
import time
from pathlib import Path

DRAMA_MODEL = "fishaudio/drama-3"
DRAMA_PORT = 8780

SECTION = re.compile(r"\[[^\[\]]+\]")
TAG = re.compile(r"</?[a-z][a-z0-9_-]*>", re.IGNORECASE)
SPOKEN = re.compile(r"\{([^}]*)=>[^}]*\}")


def is_section(line):
    return SECTION.fullmatch(line) is not None


def performance_prompt(line):
    return SPOKEN.sub(r"\1", line).replace("*", "")


def without_cues(line):
    text = TAG.sub("", SECTION.sub(" ", line))
    text = re.sub(r"[ \t]+", " ", text).strip()
    return re.sub(r" +(?=[,.?!;:])", "", text)


def render_text(line):
    return line.get("prompt", line["say"])


def clip_key(line, wav):
    """Use the actual waveform for Drama timing caches, even after a retake."""
    key = hashlib.sha1(render_text(line).encode("utf-8"))
    if "prompt" in line:
        key.update(b"\x00")
        key.update(wav.read_bytes())
    return key.hexdigest()[:12]


class DramaError(RuntimeError):
    pass


class DramaStudio:
    def __init__(self, port):
        self.port = port
        app_dir = Path(os.environ.get("DRAMA_STUDIO_HOME") or
                       Path.home() / "Library/Application Support/DramaStudio")
        try:
            self.token = (app_dir / "api-token").read_text("utf-8").strip()
        except FileNotFoundError:
            self.token = ""
        except OSError as exc:
            raise DramaError(f"Could not read the Drama Studio API token in {app_dir}: {exc.strerror}") from exc

    def _request(self, path, payload=None):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
        headers = {"Authorization": f"Bearer {self.token}"} if self.token else {}
        if body is not None:
            headers["Content-Type"] = "application/json"
        for attempt in range(4):
            conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=600 if body is not None else 5)
            try:
                conn.request("POST" if body is not None else "GET", path, body, headers)
                response = conn.getresponse()
                data = response.read()
            except (OSError, http.client.HTTPException) as exc:
                raise DramaError(
                    f"Drama Studio API on 127.0.0.1:{self.port} could not answer. "
                    f"Start the local API and check its generation status. ({exc})"
                ) from exc
            finally:
                conn.close()
            if response.status == 200:
                return data, response.headers
            if response.status == 429 and attempt < 3:
                retry_after = response.getheader("Retry-After", "")
                delay = int(retry_after) if retry_after.isascii() and retry_after.isdigit() and len(retry_after) < 5 else 2
                time.sleep(min(10, max(1, delay)))
                continue
            if response.status == 401:
                raise DramaError("Drama Studio rejected the API token. Check the api-token file in DRAMA_STUDIO_HOME or the default app folder.")
            detail = data[:500].decode("utf-8", errors="replace").strip()
            raise DramaError(f"Drama Studio returned HTTP {response.status}: {detail}")

    def snapshot(self):
        data, _ = self._request("/v1/models")
        try:
            models = json.loads(data)["data"]
            for model in models:
                if model["engine"] == "drama3" and model["id"] == DRAMA_MODEL and model["mock"] is False:
                    return model["snapshot"]
        except (ValueError, KeyError, TypeError) as exc:
            raise DramaError("Unexpected Drama Studio model list. Use Drama Studio 3.1 or a compatible release.") from exc
        raise DramaError("Set up Fish Audio Drama 3 in Drama Studio and start its production API.")

    def speak(self, prompt, reference, transcript, language, expressiveness):
        data, headers = self._request("/v1/audio/speech", {
            "model": "drama3",
            "input": prompt,
            "references": [{"audio_path": str(reference.resolve()), "text": transcript}],
            "language": "zh-Hans" if language == "zh" else language,
            "expressiveness": expressiveness,
            "apply_pronunciation": False,
            "response_format": "wav",
            "stream": False,
        })
        if headers.get("X-Drama-Engine") != "drama3" or headers.get("X-Drama-Model") != DRAMA_MODEL:
            raise DramaError("Unexpected synthesis engine in the Drama Studio response.")
        return data
