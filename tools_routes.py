import os
import re
import tempfile
import io
import zipfile
from flask import Blueprint, request, jsonify, send_file
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS
from scapy.all import rdpcap, IP, TCP, Raw

tools_routes_bp = Blueprint("tools_routes", __name__, url_prefix="/tools")

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


def _get_gps_info(exif_data):
    """Pull the GPSInfo sub-IFD out of a raw exif mapping."""
    for tag, value in exif_data.items():
        if TAGS.get(tag, tag) == "GPSInfo" and isinstance(value, dict):
            return {GPSTAGS.get(k, k): v for k, v in value.items()}
    return {}


def _to_degrees(val):
    d, m, s = float(val[0]), float(val[1]), float(val[2])
    return d + m / 60.0 + s / 3600.0


def _parse_gps(gps):
    if not gps:
        return None
    try:
        lat = gps.get("GPSLatitude")
        lat_ref = gps.get("GPSLatitudeRef", "N")
        lon = gps.get("GPSLongitude")
        lon_ref = gps.get("GPSLongitudeRef", "E")
        if lat and lon:
            lat_val = _to_degrees(lat) * (-1 if lat_ref != "N" else 1)
            lon_val = _to_degrees(lon) * (-1 if lon_ref != "E" else 1)
            maps = f"https://www.google.com/maps/search/?api=1&query={lat_val},{lon_val}"
            return {"latitude": lat_val, "longitude": lon_val, "map_link": maps}
    except Exception:
        pass
    return None


# ── Metadata Viewer ─────────────────────────────────────────────────────────

@tools_routes_bp.route("/metadata-scan", methods=["POST"])
def metadata_scan():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded."}), 400
    f = request.files["file"]
    if f.filename == "":
        return jsonify({"error": "No file selected."}), 400
    f.seek(0, os.SEEK_END); size = f.tell(); f.seek(0)
    if size > MAX_FILE_SIZE:
        return jsonify({"error": "File exceeds the 10 MB limit."}), 400
    try:
        image = Image.open(f.stream)
        raw_exif = image.getexif()
        metadata = {}
        if raw_exif:
            for tag_id, val in raw_exif.items():
                name = TAGS.get(tag_id, str(tag_id))
                if isinstance(val, bytes):
                    val = val.decode("utf-8", errors="ignore").strip("\x00")
                metadata[name] = str(val)
            gps = _parse_gps(_get_gps_info(raw_exif))
            if gps:
                metadata["_gps"] = gps
        # Also expose PIL info dict (e.g. comment field in JPEG)
        for k, v in (image.info or {}).items():
            skey = str(k)
            if skey not in metadata:
                if isinstance(v, bytes):
                    v = v.decode("utf-8", errors="ignore")
                metadata[skey] = str(v)
        return jsonify({"metadata": metadata})
    except Exception as exc:
        return jsonify({"error": f"Failed to read metadata: {exc}"}), 400


# ── File Signature / Binwalk-style Scanner ───────────────────────────────────

SIGNATURES = {
    "JPEG Image":    b"\xff\xd8\xff",
    "PNG Image":     b"\x89PNG",
    "ZIP Archive":   b"PK\x03\x04",
    "PDF Document":  b"%PDF-",
    "GIF Image":     b"GIF8",
    "RAR Archive":   b"Rar!\x1a\x07",
}


@tools_routes_bp.route("/file-scan", methods=["POST"])
def file_scan():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded."}), 400
    f = request.files["file"]
    if f.filename == "":
        return jsonify({"error": "No file selected."}), 400
    f.seek(0, os.SEEK_END); size = f.tell(); f.seek(0)
    if size > MAX_FILE_SIZE:
        return jsonify({"error": "File exceeds the 10 MB limit."}), 400
    data = f.read()
    matches = []
    for name, sig in SIGNATURES.items():
        off = 0
        while True:
            pos = data.find(sig, off)
            if pos == -1:
                break
            matches.append({"type": name, "offset": pos, "offset_hex": f"0x{pos:X}"})
            off = pos + 1
    matches.sort(key=lambda x: x["offset"])
    distinct = {m["type"] for m in matches}
    hidden_detected = len(distinct) > 1 or any(m["offset"] > 0 for m in matches)
    embed_zip_offset = next(
        (m["offset"] for m in matches if m["type"] == "ZIP Archive" and m["offset"] > 0),
        None,
    )
    return jsonify({
        "matches": matches,
        "hidden_detected": hidden_detected,
        "embed_zip_offset": embed_zip_offset,
    })


@tools_routes_bp.route("/extract-zip", methods=["POST"])
def extract_zip_route():
    if "file" not in request.files:
        return "No file uploaded.", 400
    f = request.files["file"]
    try:
        offset = int(request.form.get("offset", "0"))
    except ValueError:
        return "Invalid offset.", 400
    f.seek(offset)
    zip_bytes = f.read()
    if not zip_bytes.startswith(b"PK\x03\x04"):
        return "Offset does not point to a valid ZIP header.", 400
    try:
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
            zf.testzip()
    except Exception as exc:
        return f"ZIP at offset is corrupted: {exc}", 400
    return send_file(
        io.BytesIO(zip_bytes),
        mimetype="application/zip",
        as_attachment=True,
        download_name="extracted_archive.zip",
    )


# ── Strings Extractor ────────────────────────────────────────────────────────

_STRINGS_RE = re.compile(b"[\x20-\x7e]{4,}")


@tools_routes_bp.route("/strings-extract", methods=["POST"])
def strings_extract():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded."}), 400
    f = request.files["file"]
    if f.filename == "":
        return jsonify({"error": "No file selected."}), 400
    f.seek(0, os.SEEK_END); size = f.tell(); f.seek(0)
    if size > MAX_FILE_SIZE:
        return jsonify({"error": "File exceeds the 10 MB limit."}), 400
    data = f.read()
    found = [m.group().decode("utf-8", errors="ignore") for m in _STRINGS_RE.finditer(data)]
    return jsonify({"strings": found})


# ── PCAP Analyzer ────────────────────────────────────────────────────────────

@tools_routes_bp.route("/pcap-analyze", methods=["POST"])
def pcap_analyze():
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded."}), 400
    f = request.files["file"]
    if f.filename == "":
        return jsonify({"error": "No file selected."}), 400
    f.seek(0, os.SEEK_END); size = f.tell(); f.seek(0)
    if size > MAX_FILE_SIZE:
        return jsonify({"error": "File exceeds the 10 MB limit."}), 400

    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pcap") as tmp:
            f.save(tmp.name)
            tmp_path = tmp.name
        packets = rdpcap(tmp_path)
        streams: dict = {}
        for idx, pkt in enumerate(packets):
            if not (pkt.haslayer(IP) and pkt.haslayer(TCP) and pkt.haslayer(Raw)):
                continue
            payload = bytes(pkt[Raw].load)
            is_http = (
                payload.startswith(b"GET ")
                or payload.startswith(b"POST ")
                or payload.startswith(b"PUT ")
                or payload.startswith(b"DELETE ")
                or payload.startswith(b"HTTP/1.")
                or pkt[TCP].dport == 80
                or pkt[TCP].sport == 80
            )
            if not is_http:
                continue
            src = pkt[IP].src; sport = pkt[TCP].sport
            dst = pkt[IP].dst; dport = pkt[TCP].dport
            key = tuple(sorted([(src, sport), (dst, dport)]))
            if key not in streams:
                streams[key] = {
                    "endpoints": f"{src}:{sport} <-> {dst}:{dport}",
                    "packets": [],
                }
            streams[key]["packets"].append({
                "packet_num": idx + 1,
                "direction": f"{src}:{sport} -> {dst}:{dport}",
                "payload": payload.decode("utf-8", errors="ignore"),
            })
        return jsonify({"streams": list(streams.values())})
    except Exception as exc:
        return jsonify({"error": f"Failed to parse PCAP: {exc}"}), 400
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except Exception:
                pass
