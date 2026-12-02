"""An https transport through the curl command, for machines where Python's own TLS loses the end of replies.

On one Windows machine in November 2026 every urlopen from Python 3.14 (OpenSSL 3.5) stopped after 32 KB, at TLS 1.2 or 1.3, while
curl.exe (which uses Windows' own TLS) and GDAL fetched the same files whole. MAPBUILD_CURL=1 then sends the builder's urlopen calls
through curl. curl is held to https for the request and every redirect, the reply goes to a temporary file rather than memory, and a
reply of 400 or more raises HTTPError as urllib would. GDAL's own reads (satellite scenes, lidar tiles) are not affected."""

import email.parser
import os
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.request
import urllib.response

MAX_REDIRECTS = 5
CONNECT_S = 30
STALL_S = 120  # give up when fewer than 1 KB/s arrive for this long; a big file may take as long as it needs otherwise


def last_headers(dump: str) -> tuple[int, str, email.message.Message]:
    """The status and headers of the last reply in curl's header dump, which holds one block for each redirect followed."""
    blocks = [b for b in dump.replace("\r\n", "\n").split("\n\n") if b.strip().startswith("HTTP/")]
    if not blocks:
        raise urllib.error.URLError("curl gave no reply headers")
    status_line, _, rest = blocks[-1].strip().partition("\n")
    parts = status_line.split(" ", 2)
    if len(parts) < 2 or not parts[1].isdigit():
        raise urllib.error.URLError(f"curl gave an unexpected status line: {status_line[:80]}")
    return int(parts[1]), parts[2] if len(parts) > 2 else "", email.parser.Parser().parsestr(rest, headersonly=True)


def curl_command(req: urllib.request.Request, header_file: str) -> list[str]:
    url = req.full_url
    if not url.startswith("https://"):
        raise urllib.error.URLError("only https is fetched")
    command = [shutil.which("curl") or "curl", "--silent", "--show-error", "--location", "--max-redirs", str(MAX_REDIRECTS),
               "--proto", "=https", "--proto-redir", "=https", "--connect-timeout", str(CONNECT_S),
               "--speed-limit", "1024", "--speed-time", str(STALL_S), "--dump-header", header_file, "--output", "-",
               "--request", req.get_method()]
    for name, value in req.header_items():
        command += ["--header", f"{name}: {value}"]
    if req.data is not None:
        command += ["--data-binary", "@-"]
    return command + ["--", url]


class CurlHTTPS(urllib.request.HTTPSHandler):
    def https_open(self, req):
        with tempfile.NamedTemporaryFile("w+", suffix=".headers", delete=False) as headers_out:
            header_file = headers_out.name
        body = tempfile.TemporaryFile()
        try:
            data = req.data if isinstance(req.data, (bytes, bytearray)) or req.data is None else b"".join(req.data)
            done = subprocess.run(curl_command(req, header_file), input=data, stdout=body, stderr=subprocess.PIPE, check=False)
            with open(header_file, encoding="latin-1") as dumped:
                dump = dumped.read()
        finally:
            try:
                os.remove(header_file)
            except OSError:
                pass
        if done.returncode != 0:
            body.close()
            raise urllib.error.URLError(f"curl failed ({done.returncode}): {done.stderr.decode(errors='replace').strip()[:200]}")
        status, reason, headers = last_headers(dump)
        body.seek(0)
        if status >= 400:
            raise urllib.error.HTTPError(req.full_url, status, reason, headers, body)
        reply = urllib.response.addinfourl(body, headers, req.full_url, status)
        reply.msg = reason  # urllib's response processors read it
        return reply
