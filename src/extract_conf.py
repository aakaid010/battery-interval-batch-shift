"""Stream confirmatory-dataset cells one at a time from a Zenodo zip; keep compact summaries.

Same summary as src/extract.py, except charge time (docs/protocol_confirmatory.md):
time from first to last sample with current > 0.045 x nominal A, no ordering assumption.

Usage: python -I src/extract_conf.py <dataset> <zip_name> <groups_csv> <out_dir>
"""
import csv, ctypes, gc, io, json, os, struct, sys, threading, time, zipfile, zlib
from ctypes import wintypes
from concurrent.futures import ThreadPoolExecutor
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from remotezip import HttpRangeFile, open_remote  # noqa: E402
from safeload import safe_load  # noqa: E402

CHUNK, NCONN = 4_000_000, 8


class RssMonitor:
    """Working-set sampler (fixed handle types vs. src/extract.py)."""
    class PMC(ctypes.Structure):
        _fields_ = [("cb", wintypes.DWORD), ("PageFaultCount", wintypes.DWORD)] + [
            (n, ctypes.c_size_t) for n in ("PeakWorkingSetSize", "WorkingSetSize", "QuotaPeakPagedPoolUsage",
                                           "QuotaPagedPoolUsage", "QuotaPeakNonPagedPoolUsage",
                                           "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage")]

    def __init__(self):
        k32, psapi = ctypes.WinDLL("kernel32"), ctypes.WinDLL("psapi")
        k32.GetCurrentProcess.restype = wintypes.HANDLE
        psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(self.PMC), wintypes.DWORD]
        psapi.GetProcessMemoryInfo.restype = wintypes.BOOL
        self._h, self._get = k32.GetCurrentProcess(), psapi.GetProcessMemoryInfo
        self._pmc = self.PMC(); self._pmc.cb = ctypes.sizeof(self.PMC)
        self.peak = 0
        threading.Thread(target=self._loop, daemon=True).start()

    def rss(self):
        if not self._get(self._h, ctypes.byref(self._pmc), self._pmc.cb):
            raise OSError("GetProcessMemoryInfo failed")
        return self._pmc.WorkingSetSize

    def _loop(self):
        while True:
            self.peak = max(self.peak, self.rss()); time.sleep(0.2)

    def take_peak(self):
        p, self.peak = max(self.peak, self.rss()), 0
        return p


def fetch_range(url, start, length):
    offs = list(range(start, start + length, CHUNK))

    def get(o):
        r = HttpRangeFile(url); r.seek(o)
        return r.read(min(CHUNK, start + length - o))
    with ThreadPoolExecutor(NCONN) as ex:
        return b"".join(ex.map(get, offs))


def member_bytes(url, info):
    hdr = fetch_range(url, info.header_offset, 30)
    sig, *_, nlen, elen = struct.unpack("<IHHHHHIIIHH", hdr)
    assert sig == 0x04034B50, "bad local header"
    data = fetch_range(url, info.header_offset + 30 + nlen + elen, info.compress_size)
    if info.compress_type == zipfile.ZIP_DEFLATED:
        out = zlib.decompressobj(-15).decompress(data)
    elif info.compress_type == zipfile.ZIP_STORED:
        out = data
    else:
        raise ValueError(f"unsupported compression {info.compress_type}")
    del data
    assert len(out) == info.file_size and zlib.crc32(out) == info.CRC, "size/crc mismatch"
    return out


def summarise(d):
    cd = d["cycle_data"]
    nominal = d.get("nominal_capacity_in_Ah")
    nominal = float(nominal) if nominal is not None else np.nan
    thr = 0.045 * nominal if np.isfinite(nominal) else np.nan
    cyc = np.array([c["cycle_number"] for c in cd], dtype=np.int64)
    mx = lambda a: float(np.max(a)) if len(a) else np.nan  # noqa: E731
    qd = np.array([mx(c["discharge_capacity_in_Ah"]) for c in cd])
    qc = np.array([mx(c["charge_capacity_in_Ah"]) for c in cd])
    early = [c for c in cd if c["cycle_number"] <= 100]
    n = len(early)
    qdlin = np.full((n, 1000), np.nan, dtype=np.float32)
    tmin, tmean, tmax, chg_t = (np.full(n, np.nan) for _ in range(4))
    for i, c in enumerate(early):
        q = c.get("Qdlin")
        if q is not None and len(q) == 1000:
            qdlin[i] = np.asarray(q, dtype=np.float32)
        T = c.get("temperature_in_C")
        T = np.asarray(T if T is not None else [], dtype=float)
        if T.size and np.isfinite(T).any():
            tmin[i], tmean[i], tmax[i] = np.nanmin(T), np.nanmean(T), np.nanmax(T)
        I = np.asarray(c.get("current_in_A") or [], dtype=float)
        t = np.asarray(c.get("time_in_s") or [], dtype=float)
        if I.size and t.size == I.size and np.isfinite(thr):
            on = np.where(I > thr)[0]
            if on.size:
                chg_t[i] = t[on[-1]] - t[on[0]]
    meta = {k: v for k, v in d.items() if k != "cycle_data"}
    return dict(cyc=cyc, qd=qd, qc=qc, e_cyc=np.array([c["cycle_number"] for c in early], dtype=np.int64),
                qdlin=qdlin, tmin=tmin, tmean=tmean, tmax=tmax, chg_t=chg_t), meta


def main(dataset, zip_name, groups_csv, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    url = f"https://zenodo.org/records/19688272/files/{zip_name}?download=1"
    members = [r["zip_member"] for r in csv.DictReader(open(groups_csv)) if r["dataset"] == dataset]
    raw, f = open_remote(url)
    z = zipfile.ZipFile(f)
    infos = {i.filename: i for i in z.infolist()}
    mon, t0, done = RssMonitor(), time.time(), 0
    failed_path = os.path.join(out_dir, "_load_failures.csv")
    for k, m in enumerate(members):
        cid = os.path.basename(m)[:-4]
        out = os.path.join(out_dir, cid + ".npz")
        if os.path.exists(out):
            continue
        info = infos[m]
        try:
            b = member_bytes(url, info)
            d = safe_load(io.BytesIO(b))
            del b
            arrs, meta = summarise(d)
            del d
        except Exception as e:  # restricted unpickler refusal or malformed file -> drop & log
            with open(failed_path, "a") as fh:
                fh.write(f"{cid},{type(e).__name__}: {str(e)[:200]}\n")
            print(f"[{k+1}/{len(members)}] {cid} FAILED {type(e).__name__}: {str(e)[:120]}", flush=True)
            gc.collect()
            continue
        tmp = out + ".tmp.npz"
        np.savez_compressed(tmp, meta=np.array(json.dumps(meta, default=str)), **arrs)
        os.replace(tmp, out)
        ncyc = len(arrs["cyc"])
        del arrs, meta
        gc.collect()
        done += info.compress_size
        print(f"[{k+1}/{len(members)}] {cid} cycles={ncyc} {done/1e6:.0f}MB "
              f"{done/1e6/(time.time()-t0):.2f}MB/s peak_rss_MB={mon.take_peak()/1e6:.0f} "
              f"uncompressed_MB={info.file_size/1e6:.0f}", flush=True)
    print(f"DONE {dataset}", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:5])
