"""Minimal HTTP range-request file object so zipfile can read single members of a remote zip."""
import io, time, urllib.request

class HttpRangeFile(io.RawIOBase):
    def __init__(self, url):
        self.url = url
        req = urllib.request.Request(url, method="HEAD")
        for attempt in range(8):
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    self.url = r.geturl()
                    self.size = int(r.headers["Content-Length"])
                break
            except Exception:
                if attempt == 7: raise
                time.sleep(5 * (attempt + 1))
        self.pos = 0
        self.nbytes = 0
    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos
    def seek(self, off, whence=0):
        self.pos = {0: off, 1: self.pos + off, 2: self.size + off}[whence]
        return self.pos
    def read(self, n=-1):
        if n is None or n < 0: n = self.size - self.pos
        if n == 0 or self.pos >= self.size: return b""
        end = min(self.pos + n, self.size) - 1
        req = urllib.request.Request(self.url, headers={"Range": f"bytes={self.pos}-{end}"})
        for attempt in range(8):
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    data = r.read()
                if len(data) != end - self.pos + 1:
                    raise IOError("short read")
                break
            except Exception:
                if attempt == 7: raise
                time.sleep(5 * (attempt + 1))
        self.pos += len(data); self.nbytes += len(data)
        return data
    def readinto(self, b):
        d = self.read(len(b)); b[:len(d)] = d; return len(d)


def open_remote(url, buffer_size=8 * 1024 * 1024):
    raw = HttpRangeFile(url)
    return raw, io.BufferedReader(raw, buffer_size=buffer_size)
