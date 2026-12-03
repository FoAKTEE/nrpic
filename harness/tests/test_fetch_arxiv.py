#!/usr/bin/python3 -I
"""Self-test of harness/bin/nrpic-fetch-arxiv against a local server: no request leaves the machine.

    python3 -I harness/tests/test_fetch_arxiv.py [--script PATH]

A scratch repository under <main checkout>/scratch/harness/ holds a copy of the command (and a
linked worktree wt/kb with its own copy), so its kb-data/ and locks/ are the scratch repository's.
The command is pointed at a loopback HTTP server with --test-server (accepted for loopback URLs
only) and a shorter gap (--test-gap, only with --test-server). Covered: e-print archive, HTML error
page refused, gzipped PostScript kept with a hint, unsafe and oversize members, gzip bomb, size
limit, 503 with Retry-After, no refetch of a complete entry, PDF mode (beside the e-print, version
from its record; a truncated PDF refused), arXiv API metadata in one batch (id set checked, DOCTYPE
refused, its own directory), INSPIRE metadata (eprint matched, a cut answer asked again id by id),
INSPIRE query, the gap between two requests to one service also across two processes, the
generic client name and no other identifying header, the caller's environment ignored (proxy,
GIT_DIR), the worktree's copy writing into the main checkout's store, --check, refusals.
Decision 0073 item 5: in-process, with a fake opener and every outgoing connection disabled, the
e-print, PDF and API URLs are on export.arxiv.org and carry the unchanged client name alone; a
redirect is followed within the host and not to another one; the stop marker is written on a 403
(e-print, API or INSPIRE query) and on nothing else (404, persistent 429, 503, HTML, size, DOCTYPE,
redirect); while it exists every request to that service is refused before sending, exit 77, from
the main checkout's copy and the worktree's, also for a process that was waiting on the lock when
the 403 came; the other service is still asked; the marker's path does not depend on the current
directory; --refusal-status reads only; after the marker is removed by hand the service is asked
again.
"""
import contextlib
import email.message
import gzip
import http.client
import http.server
import importlib.machinery
import importlib.util
import io
import json
import os
import shutil
import socket
import subprocess
import sys
import tarfile
import threading
import time
import urllib.error
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.realpath(__file__)))
import rc_fixture as F  # noqa: E402

AGENT = "literature-mirror/0.2 (research literature reading tool)"
GAP = 0.4


def targz(files, links=()):
    bio = io.BytesIO()
    with tarfile.open(fileobj=bio, mode="w:gz") as t:
        for name, data in files:
            ti = tarfile.TarInfo(name)
            ti.size = len(data)
            t.addfile(ti, io.BytesIO(data))
        for name, target in links:
            ti = tarfile.TarInfo(name)
            ti.type = tarfile.SYMTYPE
            ti.linkname = target
            t.addfile(ti)
    return bio.getvalue()


TEX = b"\\documentclass{article}\\begin{document}\\title{T}hello\\end{document}\n"
PDF = b"%PDF-1.4\n1 0 obj\n<< >>\nendobj\ntrailer\n<< >>\n%%EOF\n"
EPRINTS = {
    "2401.00001": (targz([("main.tex", TEX), ("fig.png", b"\x89PNG....")]), "arXiv-2401.00001v3.tar.gz"),
    "2401.00002": (b"<!DOCTYPE html><html><body>Rate limited</body></html>", None),
    "gr-qc/9412071": (gzip.compress(b"%!PS-Adobe-2.0\n%%Title: old paper\nshowpage\n"), "arXiv-gr-qc9412071v2.ps.gz"),
    "2401.00003": (targz([("ok.tex", TEX), ("../evil.tex", b"x"), ("/abs.tex", b"x"), ("big.dat", b"0" * (2 << 20))],
                         links=[("link", "/etc/passwd")]), "arXiv-2401.00003v1.tar.gz"),
    "2401.00004": (gzip.compress(b"\0" * (30 << 20)), "arXiv-2401.00004v1.gz"),
    "2401.00005": (b"x" * (2 << 20), "arXiv-2401.00005v1.gz"),
    "2401.00007": (targz([("main.tex", TEX)]), "arXiv-2401.00007v1.tar.gz"),
}
PDFS = {"gr-qc/9412071v2": PDF, "2401.00006": PDF[:-7]}
API_KNOWN = {"2401.00001": "v3", "gr-qc/9412071": "v2", "2401.00008": "v1"}
INSPIRE_KNOWN = {"2401.00001": 11, "gr-qc/9412071": 12, "2401.00008": 18, "2401.00011": 21}


class Server:
    def __init__(self):
        self.log = []                  # (t, service, path, headers)
        self.flaky = {"2401.00007": 1}
        srv = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def send(self, code, body, ctype="application/octet-stream", extra=None):
                self.send_response(code)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(body)))
                for k, v in (extra or {}).items():
                    self.send_header(k, v)
                self.end_headers()
                try:
                    self.wfile.write(body)
                except (BrokenPipeError, ConnectionResetError):
                    pass                       # the client stopped reading at its size limit

            def do_GET(self):
                u = urllib.parse.urlsplit(self.path)
                q = urllib.parse.parse_qs(u.query)
                service = "inspire" if u.path.startswith("/api/literature") else "arxiv"
                srv.log.append((time.time(), service, self.path, dict(self.headers)))
                if u.path.startswith("/e-print/"):
                    aid = u.path[len("/e-print/"):]
                    if aid == "2401.00403":
                        return self.send(403, b"Forbidden", "text/plain")
                    if aid == "2401.00503":            # a slow refusal: a second process waits on the lock
                        time.sleep(1.0)
                        return self.send(403, b"Forbidden", "text/plain")
                    if aid == "2401.00429":
                        return self.send(429, b"slow down", "text/plain", {"Retry-After": "1"})
                    if aid == "2401.00301":            # a redirect within the host: followed
                        return self.send(302, b"", "text/plain", {"Location": "/e-print/2401.00007"})
                    if aid == "2401.00302":            # to another host (still loopback, nothing listens): not followed
                        return self.send(302, b"", "text/plain",
                                         {"Location": f"http://127.0.0.2:{srv.port}/e-print/2401.00007"})
                    if srv.flaky.get(aid):
                        srv.flaky[aid] -= 1
                        return self.send(503, b"busy", "text/plain", {"Retry-After": "1"})
                    if aid not in EPRINTS:
                        return self.send(404, b"no", "text/plain")
                    body, fn = EPRINTS[aid]
                    return self.send(200, body, extra={"Content-Disposition": f'attachment; filename="{fn}"'}
                                     if fn else None)
                if u.path.startswith("/pdf/"):
                    aid = u.path[len("/pdf/"):]
                    return self.send(200, PDFS[aid], "application/pdf") if aid in PDFS else self.send(404, b"no")
                if u.path == "/api/query":
                    ids = q.get("id_list", [""])[0].split(",")
                    if "2401.00413" in ids:
                        return self.send(403, b"Forbidden", "text/plain")
                    if "2401.00009" in ids:
                        return self.send(200, b'<?xml version="1.0"?><!DOCTYPE x [<!ENTITY a "aaaa">]><feed/>',
                                         "application/atom+xml")
                    ents = "".join(
                        f"<entry><id>http://arxiv.org/abs/{a}{API_KNOWN[a]}</id><title>Title of {a}</title>"
                        f"<summary>Abstract of {a}.</summary><author><name>A. Author</name></author>"
                        f"<author><name>B. Author</name></author><published>2024-01-01T00:00:00Z</published>"
                        f'<arxiv:primary_category term="gr-qc"/><category term="gr-qc"/><category term="astro-ph.CO"/>'
                        f"<arxiv:doi>10.1000/x.{a}</arxiv:doi></entry>" for a in ids if a in API_KNOWN)
                    feed = ('<?xml version="1.0" encoding="UTF-8"?><feed xmlns="http://www.w3.org/2005/Atom" '
                            'xmlns:arxiv="http://arxiv.org/schemas/atom">' + ents + "</feed>").encode()
                    return self.send(200, feed, "application/atom+xml")
                if u.path == "/api/literature":
                    query = q.get("q", [""])[0]
                    if "forbidden" in query:
                        return self.send(403, b"Forbidden", "text/plain")
                    ids = [t[len("arxiv:"):] for t in query.split() if t.startswith("arxiv:")]
                    hits = [{"metadata": {"control_number": INSPIRE_KNOWN[a], "arxiv_eprints": [{"value": a}],
                                          "titles": [{"title": f"Title of {a}"}]}} for a in ids if a in INSPIRE_KNOWN]
                    total = len(hits) + (5 if "2401.00008" in ids and len(ids) > 1 else 0)
                    return self.send(200, json.dumps({"hits": {"total": total, "hits": hits}}).encode(),
                                     "application/json")
                return self.send(404, b"no route", "text/plain")

        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.httpd.server_address[1]
        self.url = f"http://127.0.0.1:{self.port}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def count(self, frag):
        return sum(1 for _, _, p, _ in self.log if frag in p)


def load_tool(path):
    """The command as a module (its main() is not run): for the in-process checks with a fake opener."""
    loader = importlib.machinery.SourceFileLoader("nrpic_fetch_arxiv_under_test", path)
    spec = importlib.util.spec_from_loader(loader.name, loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


@contextlib.contextmanager
def no_outgoing_connections():
    """Every outgoing connection of this process fails while the block runs (the loopback server's
    listening socket, made before, keeps working): a fake opener that was bypassed would show up as
    an error, never as a request to the outside."""
    saved = (http.client.HTTPConnection.connect, socket.create_connection)

    def refuse(*a, **k):
        raise AssertionError("an outgoing connection was attempted in an offline check")
    http.client.HTTPConnection.connect = refuse
    socket.create_connection = refuse
    try:
        yield
    finally:
        http.client.HTTPConnection.connect, socket.create_connection = saved


class FakeAnswer:
    def __init__(self, body, headers=None, status=200):
        self.body, self.status = io.BytesIO(body), status
        self.headers = email.message.Message()
        for k, v in (headers or {}).items():
            self.headers[k] = v

    def read(self, n=-1):
        return self.body.read(n)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class FakeOpener:
    """Stands in for urllib's opener: records each request (URL, method, the headers the tool set)
    and answers from a table; nothing is sent anywhere."""

    def __init__(self, answers):
        self.answers, self.calls = answers, []

    def open(self, req, timeout=None):
        self.calls.append((req.full_url, req.get_method(), sorted(req.header_items())))
        for prefix, (code, body, headers) in self.answers.items():
            if req.full_url.startswith(prefix):
                if code != 200:
                    raise urllib.error.HTTPError(req.full_url, code, "Forbidden" if code == 403 else "error",
                                                 email.message.Message(), io.BytesIO(body))
                return FakeAnswer(body, headers)
        raise urllib.error.HTTPError(req.full_url, 404, "Not Found", email.message.Message(), io.BytesIO(b""))


def offline_checks(c, cmd, unit_root):
    """Decision 0073 item 5 on the production path (no --test-server): the URLs and headers the tool
    builds, seen by a fake opener, with every outgoing connection of this process disabled."""
    mod = load_tool(cmd)
    c.ok(mod.AGENT == AGENT, f"the client string is unchanged and generic: {mod.AGENT!r}")
    real = mod.Net(unit_root)                         # building the real opener sends nothing
    kinds = {type(h).__name__: h for h in real.opener.handlers}
    c.ok("SameHostRedirect" in kinds and "HTTPRedirectHandler" not in kinds
         and ("ProxyHandler" not in kinds or kinds["ProxyHandler"].proxies == {}),
         "the real opener: no proxy, redirects only through the same-host handler", str(sorted(kinds)))
    arxiv_hosts = {urllib.parse.urlsplit(u).netloc for k, u in mod.ENDPOINTS.items() if mod.SERVICE_OF[k] == "arxiv"}
    c.ok(arxiv_hosts == {"export.arxiv.org"} and all(u.startswith("https://") for u in mod.ENDPOINTS.values()),
         "every arXiv endpoint (e-print, PDF, API) is on https://export.arxiv.org", str(mod.ENDPOINTS))
    tgz = targz([("main.tex", TEX)])
    fake = FakeOpener({
        "https://export.arxiv.org/e-print/2401.00001": (200, tgz,
                                                        {"Content-Disposition": 'attachment; filename="arXiv-2401.00001v3.tar.gz"'}),
        "https://export.arxiv.org/pdf/2401.00001": (200, PDF, {"Content-Type": "application/pdf"}),
        "https://export.arxiv.org/e-print/2401.00403": (403, b"Forbidden", None),
    })
    out = io.StringIO()
    with no_outgoing_connections(), contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        net = mod.Net(unit_root, gap=0.01, opener=fake)
        r1 = mod.fetch_source(net, "2401.00001", False)
        r2 = mod.fetch_pdf(net, "2401.00001", False)
        try:
            mod.fetch_source(net, "2401.00403", False)
            first = None
        except mod.ServiceStopped as e:
            first = e
        n_after_403 = len(fake.calls)
        try:
            mod.fetch_pdf(net, "2401.00002", False)
            second = None
        except mod.ServiceStopped as e:
            second = e
        try:                                           # a fresh Net: only the marker on disk can stop it
            mod.meta_arxiv(mod.Net(unit_root, gap=0.01, opener=fake), ["2401.00001"], True, 20)
            third = None
        except mod.ServiceStopped as e:
            third = e
    urls = [u for u, _, _ in fake.calls]
    c.ok(r1 == 0 and r2 == 0 and urls[:2] == ["https://export.arxiv.org/e-print/2401.00001",
                                              "https://export.arxiv.org/pdf/2401.00001v3"],
         "e-print and PDF requested from https://export.arxiv.org/e-print/<id> and /pdf/<id><vN>", str(urls) + out.getvalue())
    c.ok(all(m == "GET" and h == [("User-agent", AGENT)] for _, m, h in fake.calls),
         "every request is a GET whose only header set by the tool is the unchanged generic User-Agent",
         str(fake.calls))
    marker = os.path.join(unit_root, "locks", "arxiv.refused")
    text = open(marker).read() if os.path.isfile(marker) else ""
    c.ok(first is not None and first.refusal is not None and "request: GET https://export.arxiv.org/e-print/2401.00403"
         in text and "status: 403 Forbidden" in text and n_after_403 == 3,
         "a 403 from export.arxiv.org: the marker names the host and path, one request, no retry, no fallback host",
         text + str(urls))
    c.ok(second is not None and second.refusal is None and third is not None and len(fake.calls) == n_after_403,
         "after it, a PDF and an API request (a new Net too) are refused before anything reaches the opener",
         str(urls))
    # a marker that cannot be written (locks/ not writable): the run still stops sending to the service
    ro_root = os.path.join(unit_root, "readonly")
    os.makedirs(os.path.join(ro_root, "locks"))
    open(os.path.join(ro_root, "locks", "arxiv.lock"), "w").close()
    os.chmod(os.path.join(ro_root, "locks"), 0o555)
    fake2 = FakeOpener({"https://export.arxiv.org/e-print/2401.00403": (403, b"Forbidden", None)})
    errs = []
    with no_outgoing_connections(), contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        net = mod.Net(ro_root, gap=0.01, opener=fake2)
        for aid in ("2401.00403", "2401.00002"):
            try:
                mod.fetch_source(net, aid, False)
            except mod.ServiceStopped as e:
                errs.append(e)
    os.chmod(os.path.join(ro_root, "locks"), 0o755)
    c.ok(len(errs) == 2 and "NOT written" in str(errs[0]) and "this run only" in str(errs[1]) and len(fake2.calls) == 1,
         "a marker that cannot be written: said so, and the run sends nothing more to the service",
         " | ".join(map(str, errs)))


def make_repo(script):
    home = F.live_home()
    root = os.path.join(home, "scratch", "harness", f"fetch-{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}-{os.getpid()}")
    repo = os.path.join(root, "repo")
    os.makedirs(os.path.join(repo, "harness", "bin"))
    shutil.copy2(script, os.path.join(repo, "harness", "bin", "nrpic-fetch-arxiv"))
    open(os.path.join(repo, ".gitignore"), "w").write("wt/\nkb-data/\nlocks/\n")
    g = ["git", "-C", repo]
    F.sh(g + ["init", "-q", "-b", "main"])
    F.sh(g + ["-c", "user.name=t", "-c", "user.email=t@l", "add", "-A"])
    F.sh(g + ["-c", "user.name=t", "-c", "user.email=t@l", "commit", "-q", "-m", "fixture"])
    F.sh(g + ["worktree", "add", "-q", "-b", "kb/main", os.path.join(repo, "wt", "kb"), "main"])
    return root, repo


def main():
    script = os.path.join(F.LIVE, "harness", "bin", "nrpic-fetch-arxiv")
    if "--script" in sys.argv:
        script = os.path.abspath(sys.argv[sys.argv.index("--script") + 1])
    root, repo = make_repo(script)
    srv = Server()
    cmd = os.path.join(repo, "harness", "bin", "nrpic-fetch-arxiv")
    store = os.path.join(repo, "kb-data")
    c = F.Checks(f"nrpic-fetch-arxiv against a loopback server (scratch repo {repo})")
    elsewhere = os.path.join(root, "elsewhere")
    os.makedirs(elsewhere)
    unit_root = os.path.join(root, "unit")
    os.makedirs(unit_root)
    offline_checks(c, cmd, unit_root)

    def fetch(*args, env=None, test=True, script_path=cmd, cwd=elsewhere):
        extra = ["--test-server", srv.url, "--test-gap", str(GAP), "--test-max", "file=1048576",
                 "--test-max", "decompressed=10485760", "--test-max", "download=1048576"] if test else []
        return F.sh(["/usr/bin/python3", "-I", script_path] + extra + list(args), cwd=cwd, env=env, check=False,
                    timeout=300)

    def rec(*parts):
        p = os.path.join(store, "meta", *parts)
        return json.load(open(p)) if os.path.isfile(p) else None

    # 1. a good e-print, with a polluted caller environment (dead proxy, GIT_DIR) that must not matter
    polluted = dict(F.H.boot_env(), http_proxy="http://127.0.0.1:9", https_proxy="http://127.0.0.1:9",
                    HTTP_PROXY="http://127.0.0.1:9", GIT_DIR="/nonexistent", PYTHONPATH="/nonexistent")
    r = fetch("2401.00001", env=polluted)
    src = os.path.join(store, "raw", "arxiv", "2401.00001", "v3", "src")
    m = rec("arxiv", "2401.00001.json") or {}
    c.ok(r.returncode == 0 and r.stdout.strip() == src and os.path.isfile(os.path.join(src, "main.tex")),
         "e-print archive extracted under kb-data/raw/arxiv/<id>/<vN>/src; its path printed", r.stdout + r.stderr)
    c.ok(m.get("status") == "ok" and m.get("kind") == "tar" and m.get("tex_source") is True and m.get("version") == "v3",
         "download record ok, kind tar, version from Content-Disposition, TeX found", json.dumps(m)[:400])
    c.ok(r.returncode == 0 and srv.count("/e-print/2401.00001") == 1,
         "the caller's proxy variables and GIT_DIR were ignored (the request reached the loopback server directly)")
    hdrs = [h for _, _, p, h in srv.log if "2401.00001" in p][0]
    c.ok(hdrs.get("User-Agent") == AGENT and not any(k.lower() in ("from", "cookie", "authorization") for k in hdrs),
         f"generic client name ({AGENT}), no From, Cookie or Authorization header", str(hdrs))
    c.ok({k.lower() for k in hdrs} <= {"host", "user-agent", "accept-encoding", "connection"},
         "the request carries Host, User-Agent, Accept-Encoding and Connection only (nothing of the user, machine or "
         "project)", str(hdrs))

    # 2. an HTML error page served with status 200 is not recorded as ok
    r = fetch("2401.00002")
    m = rec("arxiv", "2401.00002.json") or {}
    c.ok(r.returncode == 1 and m.get("status") == "failed" and "content check" in m.get("error", "")
         and not os.path.exists(os.path.join(store, "raw", "arxiv", "2401.00002")),
         "an HTML page with status 200: recorded as failed (content check), nothing stored", json.dumps(m) + r.stderr)

    # 3. gzipped PostScript: stored as before (src/main.tex), content and the hint say what it is
    r = fetch("gr-qc/9412071")
    m = rec("arxiv", "gr-qc_9412071.json") or {}
    c.ok(r.returncode == 0 and m.get("content") == "postscript" and m.get("tex_source") is False
         and "--pdf gr-qc/9412071" in r.stderr and m.get("version") == "v2",
         "gzipped PostScript: ok as served, content postscript, no TeX, a hint to fetch the PDF", json.dumps(m) + r.stderr)

    # 4. unsafe and oversize members
    r = fetch("2401.00003")
    m = rec("arxiv", "2401.00003.json") or {}
    src3 = os.path.join(store, "raw", "arxiv", "2401.00003", "v1", "src")
    outside = [p for p in (os.path.join(store, "raw", "arxiv", "2401.00003", "v1", "evil.tex"), "/abs.tex")
               if os.path.exists(p)]
    c.ok(r.returncode == 0 and set(m.get("skipped_members", [])) >= {"../evil.tex", "/abs.tex", "link"}
         and m.get("oversize_members") == ["big.dat"] and os.path.isfile(os.path.join(src3, "ok.tex"))
         and not outside and not os.path.lexists(os.path.join(src3, "link")),
         "links, parent and absolute paths skipped; a member above the per-file limit skipped and listed",
         json.dumps(m)[:600])

    # 5./6. size limits
    r = fetch("2401.00004")
    m = rec("arxiv", "2401.00004.json") or {}
    c.ok(r.returncode == 1 and "size limit" in m.get("error", ""), "a gzip bomb is refused (inflation limit)", json.dumps(m))
    r = fetch("2401.00005")
    m = rec("arxiv", "2401.00005.json") or {}
    c.ok(r.returncode == 1 and "size limit" in m.get("error", ""), "a download above the size limit is refused", json.dumps(m))

    # 7. 503 with Retry-After, then the e-print
    n0 = srv.count("/e-print/2401.00007")
    r = fetch("2401.00007")
    c.ok(r.returncode == 0 and srv.count("/e-print/2401.00007") - n0 == 2, "503 with Retry-After: retried once, then stored",
         r.stderr)

    # 8. a complete entry is not fetched again
    n0 = len(srv.log)
    r = fetch("2401.00001")
    c.ok(r.returncode == 0 and r.stdout.strip() == src and len(srv.log) == n0, "a complete entry is not fetched again")

    # 9./10. PDF mode
    r = fetch("--pdf", "gr-qc/9412071")
    pdf = os.path.join(store, "raw", "arxiv", "gr-qc_9412071", "v2", "source.pdf")
    m = rec("arxiv-pdf", "gr-qc_9412071.json") or {}
    c.ok(r.returncode == 0 and r.stdout.strip() == pdf and open(pdf, "rb").read() == PDF and m.get("status") == "ok"
         and srv.count("/pdf/gr-qc/9412071v2") == 1 and os.path.isfile(os.path.join(os.path.dirname(pdf), "source.bin")),
         "--pdf: source.pdf beside the e-print of the same version (v2 from its record), record in meta/arxiv-pdf/",
         r.stdout + r.stderr + json.dumps(m))
    r = fetch("--pdf", "2401.00006")
    m = rec("arxiv-pdf", "2401.00006.json") or {}
    c.ok(r.returncode == 1 and "%%EOF" in m.get("error", ""), "a truncated PDF is refused", json.dumps(m))

    # 11./12. arXiv API metadata
    n0 = srv.count("/api/query")
    r = fetch("--meta", "--service", "arxiv", "2401.00001", "gr-qc/9412071", "2401.00010")
    a1, a2, a3 = rec("arxiv-api", "2401.00001.json") or {}, rec("arxiv-api", "gr-qc_9412071.json") or {}, \
        rec("arxiv-api", "2401.00010.json") or {}
    c.ok(srv.count("/api/query") - n0 == 1, "three ids asked of the arXiv API in one request")
    c.ok(r.returncode == 1 and a1.get("status") == "ok" and a1.get("version") == "v3" and a1.get("title") == "Title of 2401.00001"
         and a1.get("authors") == ["A. Author", "B. Author"] and a1.get("categories") == ["gr-qc", "astro-ph.CO"]
         and a2.get("version") == "v2" and a3.get("status") == "not-found",
         "API records: version, title, authors, categories; an id missing from the answer is not-found (exit 1)",
         json.dumps([a1, a3])[:800])
    files = os.listdir(os.path.join(store, "meta", "arxiv"))
    c.ok(os.path.isfile(os.path.join(store, "meta", "arxiv-api", "2401.00001.xml"))
         and os.listdir(os.path.join(store, "meta", "arxiv-api", "batches"))
         and all(f.endswith(".json") and not f.endswith((".api.json", ".inspire.json")) for f in files),
         "the Atom entry and the batch as served are kept in meta/arxiv-api/; meta/arxiv/ holds download records only",
         str(files))
    r = fetch("--meta", "--service", "arxiv", "2401.00009")
    m = rec("arxiv-api", "2401.00009.json") or {}
    c.ok(r.returncode == 1 and "DOCTYPE" in m.get("error", ""), "an API answer with a DOCTYPE or entity is refused before parsing",
         json.dumps(m))

    # 13. INSPIRE
    n0 = srv.count("/api/literature")
    r = fetch("--meta", "--service", "inspire", "--batch", "5", "2401.00001", "gr-qc/9412071", "2401.00012")
    i1, i3 = rec("inspire", "2401.00001.json") or {}, rec("inspire", "2401.00012.json") or {}
    c.ok(r.returncode == 0 and srv.count("/api/literature") - n0 == 1 and i1.get("status") == "ok"
         and i1["record"]["control_number"] == 11 and i3.get("status") == "not-found",
         "INSPIRE: one request for three ids, each matched by its eprint; an id without a record is not-found",
         json.dumps([i1, i3])[:800])
    n0 = srv.count("/api/literature")
    r = fetch("--meta", "--service", "inspire", "2401.00008", "2401.00011")
    c.ok(r.returncode == 0 and srv.count("/api/literature") - n0 == 3 and (rec("inspire", "2401.00008.json") or {}).get(
         "status") == "ok", "an INSPIRE answer cut short (hits.total above the hits) is asked again id by id", r.stderr)
    r = fetch("--inspire-query", "t black hole and date 2020")
    qd = os.path.join(store, "meta", "inspire", "query")
    c.ok(r.returncode == 0 and os.path.isdir(qd) and len(os.listdir(qd)) == 1, "--inspire-query writes meta/inspire/query/<sha16>.json",
         r.stdout + r.stderr)

    # 15. the gap: within one process and across two at once
    pa = subprocess.Popen(["/usr/bin/python3", "-I", cmd, "--test-server", srv.url, "--test-gap", str(GAP), "--pdf",
                           "2401.00006", "--refresh"], cwd=elsewhere, env=F.H.boot_env(), stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE)
    pb = subprocess.Popen(["/usr/bin/python3", "-I", cmd, "--test-server", srv.url, "--test-gap", str(GAP), "--meta",
                           "--service", "arxiv", "--refresh", "2401.00001"], cwd=elsewhere, env=F.H.boot_env(),
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    pa.wait(120)
    pb.wait(120)
    gaps = {}
    for svc in ("arxiv", "inspire"):
        ts = sorted(t for t, s, _, _ in srv.log if s == svc)
        gaps[svc] = min((b - a for a, b in zip(ts, ts[1:])), default=None)
    c.ok(all(g is None or g >= GAP - 0.02 for g in gaps.values()),
         f"every two requests to one service at least the gap apart, two processes included (smallest: "
         f"arxiv {gaps['arxiv']:.2f} s, inspire {gaps['inspire']:.2f} s; gap {GAP} s)")

    # 17. the worktree's copy writes into the main checkout's store
    wcmd = os.path.join(repo, "wt", "kb", "harness", "bin", "nrpic-fetch-arxiv")
    r = fetch("--meta", "--service", "arxiv", "2401.00008", script_path=wcmd, cwd=os.path.join(repo, "wt", "kb"))
    c.ok(r.returncode == 0 and os.path.isfile(os.path.join(store, "meta", "arxiv-api", "2401.00008.json"))
         and not os.path.exists(os.path.join(repo, "wt", "kb", "kb-data")),
         "called as wt/kb/harness/bin/nrpic-fetch-arxiv: writes the main checkout's kb-data/, nothing in the worktree",
         r.stdout + r.stderr)

    # 18. --check, no network
    n0 = len(srv.log)
    r = fetch("--check", "gr-qc/9412071", "2401.00001", test=False)
    c.ok(r.returncode == 0 and "postscript" in r.stdout and "no TeX" in r.stdout and "source.pdf" in r.stdout
         and len(srv.log) == n0, "--check re-runs the content checks on the store without a request", r.stdout + r.stderr)
    sb = os.path.join(store, "raw", "arxiv", "2401.00001", "v3", "source.bin")
    os.chmod(sb, 0o644)
    open(sb, "ab").write(b"x")
    r = fetch("--check", "2401.00001", test=False)
    c.ok(r.returncode == 1 and ("PROBLEMS" in r.stdout or "FAILS" in r.stdout), "--check catches a changed source.bin", r.stdout)

    # 22.-23. redirects: within the host followed, to another host not (decision 0073 item 5)
    r = fetch("2401.00301")
    c.ok(r.returncode == 0 and (rec("arxiv", "2401.00301.json") or {}).get("status") == "ok",
         "a redirect within the host is followed and the e-print stored", r.stdout + r.stderr)
    n0 = len(srv.log)
    r = fetch("2401.00302")
    m = rec("arxiv", "2401.00302.json") or {}
    c.ok(r.returncode == 1 and "redirect" in m.get("error", "") and "not followed" in m.get("error", "")
         and len(srv.log) - n0 == 1, "a redirect to another host is not followed: one request, recorded as failed",
         json.dumps(m) + r.stderr)

    # 24.-26. failures that are not a refusal write no marker (decision 0073 item 5: 403 only)
    amark = os.path.join(repo, "locks", "arxiv.refused")
    imark = os.path.join(repo, "locks", "inspire.refused")
    r = fetch("2401.00404")
    c.ok(r.returncode == 1 and "404" in (rec("arxiv", "2401.00404.json") or {}).get("error", ""),
         "a 404 is recorded as failed (exit 1)", r.stderr)
    n0 = srv.count("/e-print/2401.00429")
    r = fetch("2401.00429")
    c.ok(r.returncode == 1 and srv.count("/e-print/2401.00429") - n0 == 5
         and "429" in (rec("arxiv", "2401.00429.json") or {}).get("error", ""),
         "a 429 that persists: five attempts as before, recorded as failed (exit 1)", r.stderr)
    r = fetch("--refusal-status", test=False)
    c.ok(not os.path.lexists(amark) and not os.path.lexists(imark) and r.returncode == 0
         and "arxiv: not stopped" in r.stdout and "inspire: not stopped" in r.stdout,
         "no marker after 404, persistent 429, 503, HTML, size limits, DOCTYPE and a refused redirect; "
         "--refusal-status says so (exit 0)", r.stdout + r.stderr)

    # 27.-29. a 403 on an e-print: marker, record, the rest of the list not tried
    n0, n404 = srv.count("/e-print/2401.00403"), srv.count("/e-print/2401.00404")
    r = fetch("2401.00403", "2401.00404")
    text = open(amark).read() if os.path.isfile(amark) else ""
    m = rec("arxiv", "2401.00403.json") or {}
    c.ok(r.returncode == 77 and "REFUSED" in r.stderr and amark in r.stderr and srv.count("/e-print/2401.00403") - n0 == 1
         and srv.count("/e-print/2401.00404") == n404 and "not tried (1): 2401.00404" in r.stderr,
         "a 403: exit 77, the message names the marker, one request (no retry), the rest of the list not tried",
         r.stderr)
    c.ok(all(s in text for s in ("time_utc: 20", "service: arxiv", f"request: GET {srv.url}/e-print/2401.00403",
                                 "ids: 2401.00403", "status: 403 Forbidden", f"by hand only, rm {amark}",
                                 "orchestrator", "by the user if a refusal repeats"))
         and "?" not in text.split("request: ")[1].split("\n")[0],
         "the marker holds the time, service, host and path, ids, status and reason, and how it is removed",
         text)
    c.ok(m.get("status") == "failed" and "403" in m.get("error", "") and amark in m.get("error", ""),
         "the refused request is recorded as failed, with the marker", json.dumps(m))

    # 30.-32. while the marker exists: nothing sent to arXiv, INSPIRE still asked
    pdf_rec = json.dumps(rec("arxiv-pdf", "gr-qc_9412071.json"))
    narx, nlit = sum(1 for _, s, _, _ in srv.log if s == "arxiv"), srv.count("/api/literature")
    r1 = fetch("--pdf", "--refresh", "gr-qc/9412071")
    r2 = fetch("--meta", "--service", "arxiv", "--refresh", "2401.00001")
    r3 = fetch("2401.00008")
    c.ok(all(x.returncode == 77 and "STOPPED arxiv" in x.stderr and amark in x.stderr for x in (r1, r2, r3))
         and sum(1 for _, s, _, _ in srv.log if s == "arxiv") == narx
         and json.dumps(rec("arxiv-pdf", "gr-qc_9412071.json")) == pdf_rec,
         "with the marker: PDF, API and e-print calls exit 77 naming it, nothing sent, the stored record untouched",
         r1.stderr + r2.stderr + r3.stderr)
    r = fetch("--meta", "--refresh", "2401.00001")
    c.ok(r.returncode == 77 and sum(1 for _, s, _, _ in srv.log if s == "arxiv") == narx
         and srv.count("/api/literature") - nlit == 1 and (rec("inspire", "2401.00001.json") or {}).get("status") == "ok",
         "--meta with both services: arXiv not asked, INSPIRE asked and recorded, exit 77", r.stdout + r.stderr)
    r = fetch("2401.00001")
    c.ok(r.returncode == 0 and r.stdout.strip() == src, "an id complete in the store is still served (no request)",
         r.stdout + r.stderr)

    # 33.-35. the marker's path: the same from every directory and from the worktree's copy
    before = (os.stat(amark).st_mtime_ns, open(amark).read())
    st = [fetch("--refusal-status", test=False, cwd=d) for d in (elsewhere, os.path.join(repo, "harness"))]
    st.append(fetch("--refusal-status", test=False, script_path=wcmd, cwd=os.path.join(repo, "wt", "kb")))
    c.ok(all(x.returncode == 77 and f"arxiv: STOPPED, marker {amark}" in x.stdout and "inspire: not stopped" in x.stdout
             for x in st) and len({x.stdout for x in st}) == 1 and text.strip() in st[0].stdout.replace("\n    ", "\n"),
         "--refusal-status from two directories and from wt/kb: the same marker path and content, exit 77",
         "\n".join(x.stdout for x in st))
    narx = sum(1 for _, s, _, _ in srv.log if s == "arxiv")
    r = fetch("--meta", "--service", "arxiv", "--refresh", "2401.00008", script_path=wcmd, cwd=os.path.join(repo, "wt", "kb"))
    c.ok(r.returncode == 77 and amark in r.stderr and sum(1 for _, s, _, _ in srv.log if s == "arxiv") == narx
         and not any(os.path.exists(os.path.join(d, "locks")) for d in (elsewhere, os.path.join(repo, "wt", "kb"))),
         "the worktree's copy is stopped by the same marker, sends nothing; no locks/ outside the main checkout",
         r.stderr)
    c.ok(before == (os.stat(amark).st_mtime_ns, open(amark).read()) and before[1] == text,
         "--refusal-status and the refused calls left the marker as it was")

    # 36.-37. a 403 from INSPIRE: a marker of its own, no query text in it; arXiv's marker unchanged
    nlit = srv.count("/api/literature")
    r = fetch("--inspire-query", "secret words forbidden")
    itext = open(imark).read() if os.path.isfile(imark) else ""
    c.ok(r.returncode == 77 and "REFUSED by inspire" in r.stderr and f"request: GET {srv.url}/api/literature\n" in itext
         and "ids: none" in itext and "secret" not in itext and open(amark).read() == text,
         "an INSPIRE 403: its own marker (host and path, no query text), arXiv's marker unchanged, exit 77",
         itext + r.stderr)
    r = fetch("--meta", "--service", "inspire", "--refresh", "2401.00001")
    c.ok(r.returncode == 77 and "STOPPED inspire" in r.stderr and srv.count("/api/literature") - nlit == 1,
         "with INSPIRE's marker, INSPIRE is not asked again", r.stderr)

    # 38.-39. removed by hand (here: the test stands for the person), the services are asked again
    os.remove(amark)
    os.remove(imark)
    n0 = srv.count("/api/query")
    r = fetch("--meta", "--service", "arxiv", "--refresh", "2401.00001")
    r2 = fetch("--refusal-status", test=False)
    c.ok(r.returncode == 0 and srv.count("/api/query") - n0 == 1 and r2.returncode == 0,
         "after the markers are removed by hand, arXiv is asked again; --refusal-status exit 0", r.stderr + r2.stdout)

    # 40. a 403 to the API while a second process waits on the lock: that one sends nothing
    r = fetch("--meta", "--service", "arxiv", "2401.00413")
    c.ok(r.returncode == 77 and "ids: 2401.00413" in (open(amark).read() if os.path.isfile(amark) else ""),
         "an API 403: marker with the ids of the request, exit 77", r.stderr)
    os.remove(amark)
    n_pdf = srv.count("/pdf/")
    pa = subprocess.Popen(["/usr/bin/python3", "-I", cmd, "--test-server", srv.url, "--test-gap", str(GAP), "2401.00503"],
                          cwd=elsewhere, env=F.H.boot_env(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    t0 = time.time()
    while srv.count("/e-print/2401.00503") == 0 and time.time() - t0 < 60:
        time.sleep(0.05)
    pb = subprocess.Popen(["/usr/bin/python3", "-I", cmd, "--test-server", srv.url, "--test-gap", str(GAP), "--pdf",
                           "--refresh", "gr-qc/9412071"], cwd=elsewhere, env=F.H.boot_env(), stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, text=True)
    oa, ea = pa.communicate(timeout=120)
    ob, eb = pb.communicate(timeout=120)
    c.ok(pa.returncode == 77 and pb.returncode == 77 and "STOPPED arxiv" in eb and srv.count("/pdf/") == n_pdf,
         "a process that waited on the lock while the 403 came sends nothing (marker tested under the lock)",
         f"a {pa.returncode} {ea}\nb {pb.returncode} {eb}")
    os.remove(amark)

    # 19.-21. refusals and --ids-from
    r = fetch("--test-server", "http://example.org", "2401.00001", test=False)
    c.ok(r.returncode != 0 and "loopback" in (r.stderr + r.stdout), "--test-server accepts a loopback URL only", r.stderr)
    r = fetch("--test-gap", "0", "2401.00001", test=False)
    c.ok(r.returncode != 0 and "only with --test-server" in (r.stderr + r.stdout), "--test-gap only with --test-server", r.stderr)
    r = fetch("not-an-id", test=False)
    c.ok(r.returncode != 0 and "not an arXiv identifier" in (r.stderr + r.stdout), "a malformed identifier is refused", r.stderr)
    lst = os.path.join(elsewhere, "ids.txt")
    open(lst, "w").write("# ids\n2401.00007\narXiv:2401.00001v3  # version and prefix stripped\n")
    n0 = len(srv.log)
    r = fetch("--ids-from", lst)
    c.ok(r.returncode == 0 and len(r.stdout.split()) == 2 and len(srv.log) == n0,
         "--ids-from: comments, arXiv: prefix and version suffix handled (both stored already: no request)", r.stdout)
    c.ok(not any(urllib.parse.urlsplit(p).netloc for _, _, p, _ in srv.log), f"{len(srv.log)} requests, all to the loopback server")
    srv.httpd.shutdown()
    rc = c.done()
    if rc == 0:
        real = os.path.realpath(root)
        if os.path.dirname(real) == os.path.realpath(os.path.join(F.live_home(), "scratch", "harness")) \
                and os.path.basename(real).startswith("fetch-"):
            for dp, dn, fn in os.walk(real):
                for x in dn:
                    os.chmod(os.path.join(dp, x), 0o755)
            shutil.rmtree(real)
    else:
        print(f"kept for inspection: {root}")
    return rc


if __name__ == "__main__":
    sys.exit(main())
