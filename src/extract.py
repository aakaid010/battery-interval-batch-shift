"""Stream MATR cells one at a time from the Zenodo zip and keep a compact per-cell summary.

For every cell we keep:
  * per-cycle max discharge / charge capacity for ALL cycles (needed for cycle life),
  * for cycles with cycle_number <= 100: Qdlin (1000-pt Q(V)), internal resistance,
    temperature min/mean/max, charge time,
  * metadata incl. the structured charge protocol.
The raw pickle is never written to disk; it is decompressed in memory, loaded with a
restricted unpickler, summarised, and dropped before the next cell is processed.

Usage: python -I extract.py <out_dir>
"""
import io, json, os, struct, sys, time, zlib, zipfile, gc
from concurrent.futures import ThreadPoolExecutor
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from remotezip import HttpRangeFile, open_remote  # noqa: E402
from safeload import safe_load  # noqa: E402

URL = "https://zenodo.org/records/19688272/files/MATR.zip?download=1"
CHUNK = 4_000_000
NCONN = 8
MAX_CYCLE_FEAT = 100


def fetch_range(start, length):
    """Fetch [start, start+length) using NCONN parallel range requests."""
    offs = list(range(start, start + length, CHUNK))

    def get(o):
        r = HttpRangeFile(URL)
        r.seek(o)
        return r.read(min(CHUNK, start + length - o))

    with ThreadPoolExecutor(NCONN) as ex:
        parts = list(ex.map(get, offs))
    return b"".join(parts)


def member_bytes(info):
    hdr = fetch_range(info.header_offset, 30)
    sig, _, _, method, _, _, _, csize, usize, nlen, elen = struct.unpack("<IHHHHHIIIHH", hdr)
    assert sig == 0x04034B50, "bad local header"
    data = fetch_range(info.header_offset + 30 + nlen + elen, info.compress_size)
    if info.compress_type == zipfile.ZIP_DEFLATED:
        out = zlib.decompressobj(-15).decompress(data)
        del data  # free compressed bytes right after decompressing
    elif info.compress_type == zipfile.ZIP_STORED:
        out = data
    else:
        raise ValueError(f"unsupported compression {info.compress_type}")
    assert len(out) == info.file_size, "size mismatch"
    assert zlib.crc32(out) == info.CRC, "crc mismatch"
    return out


def summarise(d):
    cd = d["cycle_data"]
    cyc = np.array([c["cycle_number"] for c in cd], dtype=np.int32)
    qd = np.array([np.max(c["discharge_capacity_in_Ah"]) if len(c["discharge_capacity_in_Ah"]) else np.nan for c in cd])
    qc = np.array([np.max(c["charge_capacity_in_Ah"]) if len(c["charge_capacity_in_Ah"]) else np.nan for c in cd])
    early = [c for c in cd if c["cycle_number"] <= MAX_CYCLE_FEAT]
    e_cyc = np.array([c["cycle_number"] for c in early], dtype=np.int32)
    qdlin = np.full((len(early), 1000), np.nan, dtype=np.float32)
    ir = np.full(len(early), np.nan)
    tmin, tmean, tmax, chg_t = (np.full(len(early), np.nan) for _ in range(4))
    for i, c in enumerate(early):
        q = c.get("Qdlin")
        if q is not None and len(q) == 1000:
            qdlin[i] = np.asarray(q, dtype=np.float32)
        v = c.get("internal_resistance_in_ohm")
        if v is not None and np.isscalar(v):
            ir[i] = float(v)
        T = np.asarray(c.get("temperature_in_C") or [], dtype=float)
        if T.size:
            tmin[i], tmean[i], tmax[i] = np.nanmin(T), np.nanmean(T), np.nanmax(T)
        I = np.asarray(c["current_in_A"], dtype=float)
        t = np.asarray(c["time_in_s"], dtype=float)
        dis = np.where(I < -0.05)[0]
        end = dis[0] if dis.size else len(I)
        chg = np.where(I[:end] > 0.05)[0]
        if chg.size:
            chg_t[i] = t[chg[-1]] - t[chg[0]]
    meta = {k: v for k, v in d.items() if k != "cycle_data"}
    return dict(cyc=cyc, qd=qd, qc=qc, e_cyc=e_cyc, qdlin=qdlin, ir=ir,
                tmin=tmin, tmean=tmean, tmax=tmax, chg_t=chg_t), meta


class RssMonitor:
    """Samples this process's working set every 0.2 s; take_peak() returns and resets the max."""
    def __init__(self):
        import ctypes, threading
        from ctypes import wintypes

        class PMC(ctypes.Structure):
            _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD)] + [
                (n, ctypes.c_size_t) for n in ("PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage",
                                               "QuotaPagedPoolUsage", "QuotaPeakNonPagedPoolUsage",
                                               "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage")]
        self._pmc, self._c = PMC(), ctypes
        self._pmc.cb = ctypes.sizeof(PMC)
        self._h = ctypes.windll.kernel32.GetCurrentProcess()
        self._get = ctypes.windll.psapi.GetProcessMemoryInfo
        self.peak = 0
        threading.Thread(target=self._loop, daemon=True).start()

    def rss(self):
        self._get(self._h, self._c.byref(self._pmc), self._pmc.cb)
        return self._pmc.WorkingSetSize

    def _loop(self):
        while True:
            self.peak = max(self.peak, self.rss())
            time.sleep(0.2)

    def take_peak(self):
        p, self.peak = max(self.peak, self.rss()), 0
        return p


def main(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    raw, f = open_remote(URL)
    z = zipfile.ZipFile(f)
    infos = sorted([i for i in z.infolist() if i.filename.endswith(".pkl")], key=lambda i: i.filename)
    print(f"{len(infos)} members", flush=True)
    done_bytes, t0 = 0, time.time()
    mon = RssMonitor()
    for k, info in enumerate(infos):
        cid = os.path.basename(info.filename)[:-4]
        out = os.path.join(out_dir, cid + ".npz")
        if os.path.exists(out):
            continue
        b = member_bytes(info)
        d = safe_load(io.BytesIO(b))
        del b
        arrs, meta = summarise(d)
        del d
        gc.collect()
        tmp = out + ".tmp.npz"
        np.savez_compressed(tmp, meta=np.array(json.dumps(meta, default=str)), **arrs)
        os.replace(tmp, out)
        ncyc = len(arrs["cyc"])
        del arrs, meta  # free this cell's data after saving
        gc.collect()
        peak = mon.take_peak()
        done_bytes += info.compress_size
        el = time.time() - t0
        print(f"[{k+1}/{len(infos)}] {cid} cycles={ncyc} "
              f"{done_bytes/1e6:.0f}MB {done_bytes/1e6/el:.2f}MB/s "
              f"peak_rss_MB={peak/1e6:.0f} uncompressed_MB={info.file_size/1e6:.0f}", flush=True)
    print("DONE", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
