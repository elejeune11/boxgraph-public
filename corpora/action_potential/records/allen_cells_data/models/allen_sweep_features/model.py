"""Reads one current-clamp sweep of the released Allen Cell Types NWB files and measures what the sweep
table and the papers say about it: the current step (amplitude, start, duration) and the spikes during it.

The released folder has no code to run (its one script needs Python 2 and the Allen SDK, and downloads), so
this is our own reader. h5py is not installed here, so the HDF5 container is read by the small read-only
parser below (numpy and zlib only): enough of the format for these NWB 1 files (superblock 0, version-1
object headers, symbol-table groups, chunked deflate datasets). The .pkl files are never opened.

Paths read, as the Allen SDK's NwbDataSet.get_sweep reads them: /acquisition/timeseries/Sweep_N/data
(membrane potential, its `conversion` attribute to volts), /stimulus/presentation/Sweep_N/data (injected
current, `conversion` to amps) and the sampling `rate` on .../Sweep_N/starting_time.
"""

import os
import struct
import zlib

import numpy as np
from spikes import spike_times


class _H5:
    """A minimal read-only HDF5 reader."""

    def __init__(self, path):
        self.f = open(path, "rb")
        if self._read(0, 8) != b"\x89HDF\r\n\x1a\n":
            raise ValueError("not an HDF5 file")
        ver = self._read(8, 1)[0]
        if ver not in (0, 1):
            raise ValueError(f"superblock version {ver} not supported")
        b = self._read(8, 16)
        if (b[5], b[6]) != (8, 8):
            raise ValueError("only 8-byte offsets and lengths are supported")
        pos = 24 + (4 if ver == 1 else 0) + 4 * 8
        _, self.root = struct.unpack("<QQ", self._read(pos, 16))

    def close(self):
        self.f.close()

    def _read(self, pos, n):
        self.f.seek(pos)
        return self.f.read(n)

    def messages(self, addr):
        b = self._read(addr, 16)
        if b[:4] == b"OHDR":
            raise ValueError("version-2 object headers are not supported")
        ver, _, _, _, size = struct.unpack("<BBHII", b[:12])
        if ver != 1:
            raise ValueError(f"object header version {ver}")
        out, blocks = [], [(addr + 16, size)]
        while blocks:
            start, length = blocks.pop(0)
            data = self._read(start, length)
            p = 0
            while p + 8 <= length:
                mtype, msize = struct.unpack("<HH", data[p:p + 4])
                body = data[p + 8:p + 8 + msize]
                if mtype == 0x10:  # continuation
                    blocks.append(struct.unpack("<QQ", body[:16]))
                else:
                    out.append((mtype, body))
                p += 8 + msize
        return out

    def _heap(self, addr):
        b = self._read(addr, 32)
        if b[:4] != b"HEAP":
            raise ValueError("bad local heap")
        size, _, data_addr = struct.unpack("<QQQ", b[8:32])
        return self._read(data_addr, size)

    def _group_tree(self, addr, heap, out):
        b = self._read(addr, 24)
        if b[:4] != b"TREE":
            raise ValueError("bad group B-tree node")
        level, nused = b[5], struct.unpack("<H", b[6:8])[0]
        body = self._read(addr + 24, nused * 16 + 8)
        for i in range(nused):
            child = struct.unpack("<Q", body[8 + i * 16:16 + i * 16])[0]
            if level > 0:
                self._group_tree(child, heap, out)
            else:
                self._symbol_node(child, heap, out)

    def _symbol_node(self, addr, heap, out):
        b = self._read(addr, 8)
        if b[:4] != b"SNOD":
            raise ValueError("bad symbol node")
        n = struct.unpack("<H", b[6:8])[0]
        data = self._read(addr + 8, n * 40)
        for i in range(n):
            name_off, oh, ctype = struct.unpack("<QQI", data[i * 40:i * 40 + 20])
            name = heap[name_off:heap.index(b"\0", name_off)].decode()
            if ctype == 2:  # soft link: its target is in the heap
                loff = struct.unpack("<I", data[i * 40 + 24:i * 40 + 28])[0]
                out[name] = ("soft", heap[loff:heap.index(b"\0", loff)].decode())
            else:
                out[name] = ("hard", oh)

    def children(self, addr):
        out = {}
        for mtype, body in self.messages(addr):
            if mtype == 0x11:  # symbol table
                bt, hp = struct.unpack("<QQ", body[:16])
                self._group_tree(bt, self._heap(hp), out)
        return out

    def resolve(self, path):
        addr = self.root
        parts = [x for x in path.split("/") if x]
        for i, part in enumerate(parts):
            kind, val = self.children(addr)[part]
            if kind == "soft":
                rest = "/".join(parts[i + 1:])
                base = val if val.startswith("/") else "/" + "/".join(parts[:i]) + "/" + val
                return self.resolve(base + ("/" + rest if rest else ""))
            addr = val
        return addr

    @staticmethod
    def _dtype(body):
        cls, bits0 = body[0] & 0x0F, body[1]
        size = struct.unpack("<I", body[4:8])[0]
        order = ">" if bits0 & 1 else "<"
        if cls == 0:
            return np.dtype(f"{order}{'i' if bits0 & 0x08 else 'u'}{size}")
        if cls == 1:
            return np.dtype(f"{order}f{size}")
        if cls == 3:
            return np.dtype(f"S{size}")
        return None  # a class this reader does not decode

    @staticmethod
    def _space(body):
        ver, nd = body[0], body[1]
        if ver == 2 and body[3] == 0:
            return ()
        p = 8 if ver == 1 else 4
        return tuple(struct.unpack("<Q", body[p + 8 * i:p + 8 * i + 8])[0] for i in range(nd))

    def attrs(self, addr):
        out = {}
        for mtype, body in self.messages(addr):
            if mtype != 0x0C:
                continue
            ver = body[0]
            nsz, tsz, ssz = struct.unpack("<HHH", body[2:8])
            p = 8 + (1 if ver == 3 else 0)
            pad = (lambda n: (n + 7) // 8 * 8) if ver == 1 else (lambda n: n)
            name = body[p:p + nsz].rstrip(b"\0").decode()
            p += pad(nsz)
            dt = self._dtype(body[p:p + tsz])
            p += pad(tsz)
            shape = self._space(body[p:p + ssz])
            p += pad(ssz)
            if dt is None:
                continue
            n = int(np.prod(shape)) if shape else 1
            arr = np.frombuffer(body[p:p + n * dt.itemsize], dtype=dt)
            out[name] = arr.reshape(shape) if shape else arr[0]
        return out

    def dataset(self, addr):
        dt = shape = layout = None
        filters = []
        for mtype, body in self.messages(addr):
            if mtype == 0x03:
                dt = self._dtype(body)
            elif mtype == 0x01:
                shape = self._space(body)
            elif mtype == 0x08:
                layout = body
            elif mtype == 0x0B:
                filters = self._filters(body)
        if dt is None or layout is None or layout[0] != 3:
            raise ValueError("unsupported dataset")
        n = int(np.prod(shape)) if shape else 1
        cls = layout[1]
        if cls == 0:  # compact
            raw = layout[4:4 + struct.unpack("<H", layout[2:4])[0]]
        elif cls == 1:  # contiguous
            a, sz = struct.unpack("<QQ", layout[2:18])
            raw = self._read(a, sz)
        elif cls == 2:  # chunked
            nd = layout[2]
            a = struct.unpack("<Q", layout[3:11])[0]
            raw = self._chunked(a, nd, shape, dt, filters)
        else:
            raise ValueError(f"layout class {cls}")
        arr = np.frombuffer(raw[:n * dt.itemsize], dtype=dt)
        return arr.reshape(shape) if shape else arr[0]

    @staticmethod
    def _filters(body):
        ver, nf = body[0], body[1]
        p = 8 if ver == 1 else 2
        out = []
        for _ in range(nf):
            fid = struct.unpack("<H", body[p:p + 2])[0]
            long_form = ver == 1 or fid >= 256
            nlen = struct.unpack("<H", body[p + 2:p + 4])[0] if long_form else 0
            nvals = struct.unpack("<H", body[p + 6:p + 8] if long_form else body[p + 4:p + 6])[0]
            p += 8 if long_form else 6
            p += ((nlen + 7) // 8 * 8) if ver == 1 else nlen
            p += 4 * nvals + (4 if ver == 1 and nvals % 2 else 0)
            out.append(fid)
        return out

    def _chunked(self, btree, nd, shape, dt, filters):
        if len(shape) != 1:
            raise ValueError("only one-dimensional chunked datasets are supported")
        out = bytearray(shape[0] * dt.itemsize)
        for off, size, a in self._chunks(btree, nd):
            data = self._read(a, size)
            for fid in reversed(filters):
                if fid == 1:
                    data = zlib.decompress(data)
                elif fid == 2:  # shuffle
                    k = dt.itemsize
                    m = len(data) // k
                    data = np.frombuffer(data[:m * k], np.uint8).reshape(k, m).T.tobytes()
                elif fid == 3:  # fletcher32 checksum
                    data = data[:-4]
                else:
                    raise ValueError(f"filter {fid} not supported")
            start = off * dt.itemsize
            stop = min(start + len(data), len(out))
            out[start:stop] = data[:stop - start]
        return bytes(out)

    def _chunks(self, addr, nd):
        b = self._read(addr, 24)
        if b[:4] != b"TREE":
            raise ValueError("bad chunk B-tree node")
        level, nused = b[5], struct.unpack("<H", b[6:8])[0]
        ksz = 8 + 8 * nd
        body = self._read(addr + 24, nused * (ksz + 8) + ksz)
        out = []
        for i in range(nused):
            k = body[i * (ksz + 8):i * (ksz + 8) + ksz]
            size = struct.unpack("<I", k[:4])[0]
            off = struct.unpack("<Q", k[8:16])[0]
            child = struct.unpack("<Q", body[i * (ksz + 8) + ksz:i * (ksz + 8) + ksz + 8])[0]
            out += self._chunks(child, nd) if level > 0 else [(off, size, child)]
        return out


def _sweep(specimen, sweep):
    folder = os.path.join(os.environ["BOXGRAPH_SOURCE"], "full_sweeps")
    h = _H5(os.path.join(folder, f"specimen_{specimen}_ephys.nwb"))
    try:
        vpath = f"/acquisition/timeseries/Sweep_{sweep}"
        ipath = f"/stimulus/presentation/Sweep_{sweep}"
        va = h.resolve(vpath + "/data")
        ia = h.resolve(ipath + "/data")
        v = h.dataset(va).astype(float) * float(h.attrs(va)["conversion"])  # V
        i = h.dataset(ia).astype(float) * float(h.attrs(ia)["conversion"])  # A
        rate = float(h.attrs(h.resolve(vpath + "/starting_time"))["rate"])  # Hz
    finally:
        h.close()
    return v, i, rate


def run(inputs, settings):
    specimen = int(round(inputs["specimen"]))
    sweep = int(round(inputs["sweep"]))
    v, i, rate = _sweep(specimen, sweep)
    v_mV = v * 1e3
    i_pA = i * 1e12

    # the current step: the longest run of consecutive non-zero samples of the stimulus (the sweep also
    # holds a short test pulse before it)
    nz = np.flatnonzero(i_pA != 0)
    if nz.size == 0:
        return {"amp": None, "t_start": None, "t_dur": None, "n_spikes": None, "spike_class": None}
    breaks = np.flatnonzero(np.diff(nz) > 1)
    starts = np.r_[nz[0], nz[breaks + 1]]
    ends = np.r_[nz[breaks], nz[-1]]
    k = int(np.argmax(ends - starts))
    s0, s1 = int(starts[k]), int(ends[k])
    t_start = s0 / rate  # s, from the first sample of the sweep
    t_dur = (s1 - s0 + 1) / rate  # s, number of samples of the step times the sample interval
    amp = float(np.median(i_pA[s0:s1 + 1]))

    # spikes during the step, by the corpus's shared definition (upward crossings of a threshold)
    t_ms = np.arange(v_mV.size) * (1e3 / rate)
    times = spike_times(t_ms, v_mV, threshold=settings.get("threshold_mV", 0.0),
                        hysteresis=settings.get("hysteresis_mV", 10.0))
    on, off = t_start * 1e3, (s1 + 1) / rate * 1e3
    n = sum(on <= x < off for x in times)
    label = "at least 10 spikes" if n >= settings.get("min_spikes", 10) else "fewer than 10 spikes"
    return {"amp": amp, "t_start": t_start, "t_dur": t_dur, "n_spikes": float(n), "spike_class": label}
