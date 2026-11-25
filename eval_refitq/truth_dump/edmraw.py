"""Raw decoders for the memberwise-streamed CMSSW truth products in the TTbar file (no CMSSW needed).

ROOT writes these vector<T> products memberwise: a 12-byte header (byte count, version|0x4000, class version, count), then
each data member for all elements in turn. ROOT::Math classes carry 10-byte headers (version 0 + checksum). All big-endian.
Layouts were derived from the file's streamer infos and checked against the basket byte totals.
"""
import numpy as np

BE_U2, BE_U4, BE_I4, BE_F4, BE_F8 = ">u2", ">u4", ">i4", ">f4", ">f8"


def raw_entry(branch, entry):
    """Bytes of one entry of an unsplit branch."""
    offs = branch.entry_offsets
    ib = int(np.searchsorted(offs, entry, side="right") - 1)
    bk = branch.basket(ib)
    data = np.asarray(bk.data)
    first = offs[ib]
    if bk.byte_offsets is None:
        assert bk.num_entries == 1
        return data.tobytes()
    lo, hi = bk.byte_offsets[entry - first], bk.byte_offsets[entry - first + 1]
    return data[lo:hi].tobytes()


def _arr(buf, pos, n, dtype):
    a = np.frombuffer(buf, dtype=dtype, count=n, offset=pos)
    return a, pos + n * np.dtype(dtype).itemsize


def _strided(buf, pos, n, recsize, inner_off, dtype, ncomp):
    """n fixed-size records of recsize bytes; ncomp values of dtype at inner_off inside each."""
    rec = np.frombuffer(buf, dtype=np.uint8, count=n * recsize, offset=pos).reshape(n, recsize)
    sz = np.dtype(dtype).itemsize
    vals = rec[:, inner_off:inner_off + ncomp * sz].copy().view(dtype).reshape(n, ncomp)
    return vals, pos + n * recsize


def _mw_header(buf, pos):
    bc = int(np.frombuffer(buf, BE_U4, 1, pos)[0]) & 0x3FFFFFFF
    ver = int(np.frombuffer(buf, BE_U2, 1, pos + 4)[0])
    assert ver & 0x4000, f"not memberwise (version {ver:#x})"
    n = int(np.frombuffer(buf, BE_U4, 1, pos + 8)[0])
    return n, pos + 12, pos + 4 + bc


def decode_psimhits(buf, pos=0):
    n, pos, end = _mw_header(buf, pos)
    out = {}
    out["entry"], pos = _strided(buf, pos, n, 30, 18, BE_F4, 3)
    out["segment"], pos = _strided(buf, pos, n, 30, 18, BE_F4, 3)
    for k in ("pabs", "eloss", "theta", "phi", "tof"):
        out[k], pos = _arr(buf, pos, n, BE_F4)
    out["particleType"], pos = _arr(buf, pos, n, BE_I4)
    out["processType"], pos = _arr(buf, pos, n, BE_U2)
    out["detId"], pos = _arr(buf, pos, n, BE_U4)
    out["trackId"], pos = _arr(buf, pos, n, BE_U4)
    e, pos = _strided(buf, pos, n, 10, 6, BE_U4, 1)
    out["eventId"] = e[:, 0]
    assert pos == end, (pos, end)
    return out


def _simtracks_body(buf, pos, n):
    out = {}
    e, pos = _strided(buf, pos, n, 10, 6, BE_U4, 1)
    out["eventId"] = e[:, 0]
    out["trackId"], pos = _arr(buf, pos, n, BE_U4)
    out["pdgId"], pos = _arr(buf, pos, n, BE_I4)
    out["p4"], pos = _strided(buf, pos, n, 52, 20, BE_F8, 4)
    out["ivert"], pos = _arr(buf, pos, n, BE_I4)
    out["igenpart"], pos = _arr(buf, pos, n, BE_I4)
    out["tkpos"], pos = _strided(buf, pos, n, 44, 20, BE_F8, 3)
    out["tkmom"], pos = _strided(buf, pos, n, 52, 20, BE_F8, 4)
    out["crossedBoundary"], pos = _arr(buf, pos, n, "u1")
    out["idAtBoundary"], pos = _arr(buf, pos, n, BE_I4)
    out["posAtBoundary"], pos = _strided(buf, pos, n, 36, 20, BE_F4, 4)
    out["momAtBoundary"], pos = _strided(buf, pos, n, 36, 20, BE_F4, 4)
    return out, pos


def decode_simtracks(buf, pos=0):
    n, pos, end = _mw_header(buf, pos)
    out, pos = _simtracks_body(buf, pos, n)
    assert pos == end, (pos, end)
    return out


def decode_simvertices(buf, pos=0):
    n, pos, end = _mw_header(buf, pos)
    out = {}
    e, pos = _strided(buf, pos, n, 10, 6, BE_U4, 1)
    out["eventId"] = e[:, 0]
    out["pos4"], pos = _strided(buf, pos, n, 52, 20, BE_F8, 4)
    out["itrack"], pos = _arr(buf, pos, n, BE_I4)
    out["vtxId"], pos = _arr(buf, pos, n, BE_U4)
    out["procType"], pos = _arr(buf, pos, n, BE_U4)
    assert pos == end, (pos, end)
    return out


def decode_simlinks(buf, pos=0):
    """edm::DetSetVector<PixelDigiSimLink>: returns flat arrays with the detId repeated per link."""
    bc = int(np.frombuffer(buf, BE_U4, 1, pos)[0]) & 0x3FFFFFFF
    end_all = pos + 4 + bc
    pos += 6            # DetSetVector header (not memberwise)
    pos += 6            # edm::Other base (empty)
    nset, pos, end_sets = _mw_header(buf, pos)
    ids, pos = _arr(buf, pos, nset, BE_U4)
    cols = {k: [] for k in ("chan", "trackId", "cfpos", "eventId", "fract")}
    det = []
    # the data member of all DetSets shares one memberwise header; each DetSet then has its count and arrays
    n0, pos, end = _mw_header(buf, pos)
    pos -= 4
    for i in range(nset):
        n = int(np.frombuffer(buf, BE_U4, 1, pos)[0]); pos += 4
        a, pos = _arr(buf, pos, n, BE_U4); cols["chan"].append(a)
        a, pos = _arr(buf, pos, n, BE_U4); cols["trackId"].append(a)
        a, pos = _arr(buf, pos, n, BE_U4); cols["cfpos"].append(a)
        e, pos = _strided(buf, pos, n, 10, 6, BE_U4, 1); cols["eventId"].append(e[:, 0])
        a, pos = _arr(buf, pos, n, BE_F4); cols["fract"].append(a)
        det.append(np.full(n, ids[i], dtype=np.uint32))
    assert pos == end == end_sets, (pos, end, end_sets)
    out = {k: np.concatenate(v) if v else np.zeros(0) for k, v in cols.items()}
    out["detId"] = np.concatenate(det) if det else np.zeros(0, np.uint32)
    return out


def _skip_obj(buf, pos):
    bc = int(np.frombuffer(buf, BE_U4, 1, pos)[0]) & 0x3FFFFFFF
    return pos + 4 + bc


def _refvector_keys(buf, pos):
    """edm::RefVector -> (keys, new pos)."""
    end = _skip_obj(buf, pos)
    p = pos + 6         # RefVector header
    p += 6              # RefVectorBase header
    p += 6              # RefCore product_: version + 4 bytes, no byte count
    n = int(np.frombuffer(buf, BE_U4, 1, p + 6)[0])
    keys = np.frombuffer(buf, BE_U4, n, p + 10).copy()
    return keys, end


def decode_trackingparticles(buf, pos=0):
    n, pos, end = _mw_header(buf, pos)
    out = {}
    out["nHits"], pos = _arr(buf, pos, n, BE_I4)
    out["nTrackerHits"], pos = _arr(buf, pos, n, BE_I4)
    out["nTrackerLayers"], pos = _arr(buf, pos, n, BE_I4)
    g4 = []
    m0, pos, e = _mw_header(buf, pos)
    pos -= 4
    for i in range(n):
        m = int(np.frombuffer(buf, BE_U4, 1, pos)[0]); pos += 4
        tr, pos = _simtracks_body(buf, pos, m)
        g4.append(tr)
    assert pos == e, (pos, e)
    out["g4"] = g4
    gen = []
    for i in range(n):
        k, pos = _refvector_keys(buf, pos)
        gen.append(k)
    out["genKeys"] = gen
    pv = np.empty(n, np.int64)
    for i in range(n):
        e = _skip_obj(buf, pos)
        pv[i] = int(np.frombuffer(buf, BE_U4, 1, e - 4)[0])
        pos = e
    out["parentVertex"] = pv
    dec = []
    for i in range(n):
        k, pos = _refvector_keys(buf, pos)
        dec.append(k)
    out["decayVertices"] = dec
    assert pos == end, (pos, end)
    return out


def decode_trackingvertices(buf, pos=0):
    """Only the positions and event ids (the rest is skipped by byte count)."""
    n, pos, end = _mw_header(buf, pos)
    out = {}
    out["pos4"], pos = _strided(buf, pos, n, 52, 20, BE_F8, 4)
    out["inVolume"], pos = _arr(buf, pos, n, "u1")
    e, pos = _strided(buf, pos, n, 10, 6, BE_U4, 1)
    out["eventId"] = e[:, 0]
    return out


def eid_bx(eid):
    """EncodedEventId as found in this file: bits 0-15 interaction index (0 = hard interaction), bits 16-30 |bunch
    crossing|, bit 31 set for earlier crossings (only bit-31 crossings deposit late charge in the pixel links, as expected
    for bx < 0)."""
    eid = np.asarray(eid, dtype=np.int64)
    mag = (eid >> 16) & 0x7FFF
    return np.where(eid & 0x80000000, -mag, mag)


def eid_event(eid):
    return np.asarray(eid, dtype=np.int64) & 0xFFFF
