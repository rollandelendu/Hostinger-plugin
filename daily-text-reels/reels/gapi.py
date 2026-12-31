"""Google Drive + Docs access with Rolland's own sign-in (reviatex@gmail.com).

Credentials come from environment variables (set in the cloud environment's
settings, never in git, docs, logs or chat), or from a local .env file that
.gitignore keeps out of git:
    GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GOOGLE_REFRESH_TOKEN

Downloads and uploads are resumable, so ~700 MB clips survive a dropped
connection.
"""
from __future__ import annotations

import json
import os
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
TOKEN_URL = "https://oauth2.googleapis.com/token"
DRIVE = "https://www.googleapis.com/drive/v3"
UPLOAD = "https://www.googleapis.com/upload/drive/v3/files"
DOCS = "https://docs.googleapis.com/v1/documents"
FOLDER_MIME = "application/vnd.google-apps.folder"
DOC_MIME = "application/vnd.google-apps.document"
CHUNK = 16 * 1024 * 1024  # multiple of 256 KiB


def _load_env():
    f = ROOT / ".env"
    if f.exists():
        for line in f.read_text().splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"'))


class GoogleAuthError(RuntimeError):
    pass


class Google:
    def __init__(self):
        _load_env()
        missing = [k for k in ("GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET", "GOOGLE_REFRESH_TOKEN")
                   if not os.environ.get(k)]
        if missing:
            raise GoogleAuthError("missing environment variables: " + ", ".join(missing))
        self._tok, self._exp = None, 0.0
        self.s = requests.Session()

    # ------------------------------------------------------------ auth
    def token(self) -> str:
        if self._tok and time.time() < self._exp - 120:
            return self._tok
        r = requests.post(TOKEN_URL, data={
            "client_id": os.environ["GOOGLE_CLIENT_ID"],
            "client_secret": os.environ["GOOGLE_CLIENT_SECRET"],
            "refresh_token": os.environ["GOOGLE_REFRESH_TOKEN"],
            "grant_type": "refresh_token"}, timeout=30)
        if r.status_code != 200:
            # never echo the response body verbatim beyond the error code
            err = r.json().get("error", r.status_code) if r.headers.get("content-type", "").startswith("application/json") else r.status_code
            raise GoogleAuthError(f"Google sign-in refresh failed: {err}. "
                                  "If 'invalid_grant', the sign-in expired or was revoked: redo the sign-in steps in README.")
        j = r.json()
        self._tok, self._exp = j["access_token"], time.time() + j.get("expires_in", 3600)
        return self._tok

    def _h(self, extra=None):
        h = {"Authorization": f"Bearer {self.token()}"}
        h.update(extra or {})
        return h

    def req(self, method, url, retries=5, **kw):
        extra, timeout = kw.pop("headers", None), kw.pop("timeout", 120)    # kept for every retry
        for i in range(retries):
            try:
                r = self.s.request(method, url, headers=self._h(extra), timeout=timeout, **kw)
            except requests.RequestException:
                if i == retries - 1:
                    raise
                time.sleep(2 ** i)
                continue
            if r.status_code in (429, 500, 502, 503, 504) and i < retries - 1:
                time.sleep(2 ** i)
                continue
            if r.status_code >= 400:
                raise RuntimeError(f"{method} {url.split('?')[0]} -> {r.status_code}: {r.text[:300]}")
            return r

    # ------------------------------------------------------------ drive
    def meta(self, file_id, fields="id,name,mimeType,size,md5Checksum,parents,modifiedTime,webViewLink,videoMediaMetadata"):
        return self.req("GET", f"{DRIVE}/files/{file_id}", params={"fields": fields, "supportsAllDrives": True}).json()

    def list_children(self, folder_id, q_extra=""):
        out, token = [], None
        q = f"'{folder_id}' in parents and trashed=false" + (f" and {q_extra}" if q_extra else "")
        while True:
            r = self.req("GET", f"{DRIVE}/files", params={
                "q": q, "pageSize": 1000, "pageToken": token, "supportsAllDrives": True,
                "includeItemsFromAllDrives": True,
                "fields": "nextPageToken,files(id,name,mimeType,size,md5Checksum,modifiedTime,createdTime,parents,videoMediaMetadata,webViewLink)"}).json()
            out += r.get("files", [])
            token = r.get("nextPageToken")
            if not token:
                return out

    def walk_videos(self, folder_id, path="", skip_ids=()):
        """All videos under a folder, recursively: [{..., 'folder': 'B-Rolls/Used Clothing'}]."""
        vids = []
        for f in self.list_children(folder_id):
            if f["id"] in skip_ids:
                continue
            if f["mimeType"] == FOLDER_MIME:
                vids += self.walk_videos(f["id"], f"{path}/{f['name']}".strip("/"), skip_ids)
            elif f["mimeType"].startswith("video/"):
                f["folder"] = path
                vids.append(f)
        return vids

    def download(self, file_id, dest: Path, expected_size=None) -> Path:
        """Resumable download with HTTP Range: a partial file is continued, not restarted."""
        dest = Path(dest)
        part = dest.with_suffix(dest.suffix + ".part")
        size = int(expected_size or self.meta(file_id, "size")["size"])
        url = f"{DRIVE}/files/{file_id}?alt=media&supportsAllDrives=true&acknowledgeAbuse=true"
        attempts = 0
        while True:
            have = part.stat().st_size if part.exists() else 0
            if have >= size:
                break
            try:
                with self.s.get(url, headers=self._h({"Range": f"bytes={have}-"}), stream=True, timeout=120) as r:
                    if r.status_code not in (200, 206):
                        raise RuntimeError(f"download {file_id}: HTTP {r.status_code}")
                    mode = "ab" if r.status_code == 206 else "wb"
                    with open(part, mode) as fh:
                        for chunk in r.iter_content(4 * 1024 * 1024):
                            fh.write(chunk)
            except (requests.RequestException, RuntimeError):
                attempts += 1
                if attempts > 8:
                    raise
                time.sleep(min(60, 2 ** attempts))
        if part.stat().st_size != size:
            raise RuntimeError(f"download {file_id}: got {part.stat().st_size} bytes, expected {size}")
        part.rename(dest)
        return dest

    def upload(self, path: Path, folder_id: str, name: str | None = None,
               mime="video/mp4") -> dict:
        """Resumable upload in 16 MB chunks. Returns file metadata incl. size."""
        path = Path(path)
        total = path.stat().st_size
        r = self.req("POST", f"{UPLOAD}?uploadType=resumable&supportsAllDrives=true",
                     json={"name": name or path.name, "parents": [folder_id]},
                     headers={"X-Upload-Content-Type": mime, "X-Upload-Content-Length": str(total),
                              "Content-Type": "application/json; charset=UTF-8"})
        session = r.headers["Location"]
        sent, fails = 0, 0
        with open(path, "rb") as fh:
            while True:
                fh.seek(sent)
                data = fh.read(CHUNK)
                end = sent + len(data) - 1
                try:
                    rr = self.s.put(session, data=data, timeout=300, headers={
                        "Content-Length": str(len(data)),
                        "Content-Range": f"bytes {sent}-{end}/{total}" if data else f"bytes */{total}"})
                except requests.RequestException:
                    rr = None
                if rr is not None and rr.status_code in (200, 201):
                    fid = rr.json()["id"]
                    return self.meta(fid)
                if rr is not None and rr.status_code == 308:
                    rng = rr.headers.get("Range")
                    sent = int(rng.split("-")[1]) + 1 if rng else 0
                    fails = 0
                    continue
                fails += 1
                if fails > 8:
                    raise RuntimeError(f"upload failed: {rr.status_code if rr is not None else 'network'}")
                time.sleep(min(60, 2 ** fails))
                # ask the server how much it has
                q = self.s.put(session, headers={"Content-Range": f"bytes */{total}", "Content-Length": "0"}, timeout=60)
                if q.status_code in (200, 201):
                    return self.meta(q.json()["id"])
                if q.status_code == 308:
                    rng = q.headers.get("Range")
                    sent = int(rng.split("-")[1]) + 1 if rng else 0

    def upload_verified(self, path: Path, folder_id: str, name: str) -> dict:
        """Upload, then confirm Drive's size equals the local size. A link is not a delivery."""
        m = self.upload(path, folder_id, name)
        local = Path(path).stat().st_size
        if int(m.get("size", -1)) != local:
            raise RuntimeError(f"size mismatch after upload: Drive {m.get('size')} vs local {local}")
        m["verified_bytes"] = local
        return m

    def find_in_folder(self, folder_id, name, mime=None):
        q = "name = '" + name.replace("\\", "\\\\").replace("'", "\\'") + "'"
        if mime:
            q += f" and mimeType = '{mime}'"
        return self.list_children(folder_id, q)

    def create_folder(self, name, parent):
        found = self.find_in_folder(parent, name, FOLDER_MIME)
        if found:
            return found[0]
        return self.req("POST", f"{DRIVE}/files", params={"supportsAllDrives": True},
                        json={"name": name, "mimeType": FOLDER_MIME, "parents": [parent]}).json()

    def read_bytes(self, file_id) -> bytes:
        return self.req("GET", f"{DRIVE}/files/{file_id}", params={"alt": "media", "supportsAllDrives": True}).content

    def put_file(self, name, folder_id, body: bytes, mime, as_mime=None) -> dict:
        """Create or overwrite a small file this system owns, by name. as_mime converts it (an xlsx
        becomes a Google Sheet, keeping the same id and link on later updates)."""
        found = self.find_in_folder(folder_id, name, as_mime)
        info = {} if found else {"name": name, "parents": [folder_id]}
        if as_mime:
            info["mimeType"] = as_mime
        sep = "text-reels-part"
        data = (f"--{sep}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n{json.dumps(info)}\r\n"
                f"--{sep}\r\nContent-Type: {mime}\r\n\r\n").encode() + body + f"\r\n--{sep}--".encode()
        url = f"{UPLOAD}/{found[0]['id']}" if found else UPLOAD
        return self.req("PATCH" if found else "POST", url, data=data,
                        params={"uploadType": "multipart", "supportsAllDrives": True, "fields": "id,name,webViewLink"},
                        headers={"Content-Type": f"multipart/related; boundary={sep}"}).json()

    def share_anyone(self, file_id) -> str:
        """Anyone-with-link reader on a file this system created (temporary posting copy).
        Returns a direct-download URL Meta can fetch."""
        self.req("POST", f"{DRIVE}/files/{file_id}/permissions", params={"supportsAllDrives": True},
                 json={"type": "anyone", "role": "reader"})
        return f"https://drive.usercontent.google.com/download?id={file_id}&export=download&confirm=t"

    def delete(self, file_id):
        """Only ever used on files this system created (e.g. a public posting copy)."""
        self.req("DELETE", f"{DRIVE}/files/{file_id}", params={"supportsAllDrives": True})

    # ------------------------------------------------------------ docs
    def doc(self, doc_id):
        return self.req("GET", f"{DOCS}/{doc_id}", params={"includeTabsContent": True}).json()

    @staticmethod
    def _text(content):
        out = []
        for el in content:
            if "paragraph" in el:
                out.append("".join(e.get("textRun", {}).get("content", "") for e in el["paragraph"]["elements"]))
            elif "table" in el:
                for row in el["table"]["tableRows"]:
                    out.append(" | ".join(Google._text(c["content"]).strip() for c in row["tableCells"]) + "\n")
        return "".join(out)

    def doc_text(self, doc_id) -> str:
        d = self.doc(doc_id)
        parts = []

        def walk(tabs):
            for t in tabs:
                body = t.get("documentTab", {}).get("body", {}).get("content", [])
                if len(d.get("tabs", [])) > 1:
                    parts.append(f"\n=== TAB: {t['tabProperties'].get('title')} ===\n")
                parts.append(self._text(body))
                walk(t.get("childTabs", []))
        walk(d.get("tabs", []))
        return "".join(parts)

    def doc_end(self, doc_id) -> int:
        d = self.req("GET", f"{DOCS}/{doc_id}").json()
        return d["body"]["content"][-1]["endIndex"] - 1

    def doc_append(self, doc_id, text: str):
        idx = self.doc_end(doc_id)
        self.req("POST", f"{DOCS}/{doc_id}:batchUpdate",
                 json={"requests": [{"insertText": {"location": {"index": idx}, "text": text}}]})

    def doc_create(self, title, folder_id, text="") -> dict:
        f = self.req("POST", f"{DRIVE}/files", params={"supportsAllDrives": True, "fields": "id,name,webViewLink"},
                     json={"name": title, "mimeType": DOC_MIME, "parents": [folder_id]}).json()
        if text:
            self.req("POST", f"{DOCS}/{f['id']}:batchUpdate",
                     json={"requests": [{"insertText": {"location": {"index": 1}, "text": text}}]})
        return f

    def doc_replace_all(self, doc_id, text: str):
        """Replace the whole body (used only for docs this system owns: Outliers, Catalog rewrites)."""
        end = self.doc_end(doc_id)
        reqs = []
        if end > 1:
            reqs.append({"deleteContentRange": {"range": {"startIndex": 1, "endIndex": end}}})
        reqs.append({"insertText": {"location": {"index": 1}, "text": text}})
        self.req("POST", f"{DOCS}/{doc_id}:batchUpdate", json={"requests": reqs})

    def doc_batch(self, doc_id, requests_):
        return self.req("POST", f"{DOCS}/{doc_id}:batchUpdate", json={"requests": requests_}).json()

    def doc_replace_line(self, doc_id, prefix: str, new_line: str) -> bool:
        """Replace the paragraph starting with `prefix` (e.g. 'POST MODE'). Returns False if absent."""
        d = self.req("GET", f"{DOCS}/{doc_id}").json()
        for el in d["body"]["content"]:
            p = el.get("paragraph")
            if not p:
                continue
            txt = "".join(e.get("textRun", {}).get("content", "") for e in p["elements"])
            if txt.strip().upper().startswith(prefix.upper()):
                s, e = el["startIndex"], el["endIndex"] - 1
                self.doc_batch(doc_id, [
                    {"deleteContentRange": {"range": {"startIndex": s, "endIndex": e}}},
                    {"insertText": {"location": {"index": s}, "text": new_line}}])
                return True
        return False


if __name__ == "__main__":
    import sys
    g = Google()
    cmd = sys.argv[1] if len(sys.argv) > 1 else "whoami"
    if cmd == "whoami":
        print(json.dumps(g.req("GET", f"{DRIVE}/about", params={"fields": "user(emailAddress,displayName),storageQuota"}).json(), indent=2))
    elif cmd == "doc":
        print(g.doc_text(sys.argv[2]))
