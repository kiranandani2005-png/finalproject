"""MOSDAC mdapi workflow adapter for the Flask advisory service.

Reuses the official, already-verified workflow in ``backend/mosdac/mdapi.py``
(same endpoints, request shapes, response handling, and on-disk date-folder
cache) but as a library: no interactive prompts, no ``sys.exit``, and no
import-time ``config.json`` requirement. ``mdapi.py`` itself is left untouched.

Credentials and dataset come from the server-side environment only
(``MOSDAC_USERNAME`` / ``MOSDAC_PASSWORD`` / ``MOSDAC_DATASET_ID``); they are
never logged and never returned to the frontend. ``MOSDAC_API_BASE`` is not
used: the verified workflow talks to fixed MOSDAC endpoints (below), so no
separate base URL is required or invented.

Nothing here fabricates observations: ``extract_evi_observation`` returns a
value only after the scene really covers the requested coordinate and the
nearest pixel is a finite, non-masked, non-fill sample.
"""
import os
import re
from datetime import datetime, timedelta

import numpy as np
import requests

# Endpoints copied verbatim from the verified mdapi workflow (mdapi.py lines 20-25).
TOKEN_URL = "https://mosdac.gov.in/download_api/gettoken"
SEARCH_URL = "https://mosdac.gov.in/apios/datasets.json"
DOWNLOAD_URL = "https://mosdac.gov.in/download_api/download"
REFRESH_URL = "https://mosdac.gov.in/download_api/refresh-token"
LOGOUT_URL = "https://mosdac.gov.in/download_api/logout"

MOSDAC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mosdac")
# Same download directory the verified mdapi workflow writes to.
DOWNLOAD_ROOT = os.path.join(MOSDAC_DIR, "downloads")

# Search window used for scene candidates (mirrors mdapi's startTime/endTime style).
SEARCH_WINDOW_DAYS = 7
SEARCH_COUNT = "10"
BBOX_PAD_DEG = 0.5
# Frontend-safe failure reasons -> concise messages (no secrets, no raw bodies).
FAILURE_MESSAGES = {
    "no_scene": (
        "MOSDAC search returned no candidate scenes for this field area; "
        "no observation was used."
    ),
    "no_cover": (
        "None of the MOSDAC candidate scenes covers this field location; "
        "no observation was used."
    ),
    "no_valid_pixel": (
        "A MOSDAC scene covers this field, but the nearest EVI pixel is masked "
        "or invalid; no observation was used."
    ),
    "corrupted": (
        "MOSDAC scene file(s) could not be read (corrupted or incomplete) and "
        "were skipped; no observation was used."
    ),
    "unsupported": (
        "MOSDAC scene file(s) did not contain the expected EVI variables; "
        "no observation was used."
    ),
    "mixed": (
        "MOSDAC candidate scenes were checked, but none provided a readable EVI "
        "observation covering this field (outside the field area or unreadable); "
        "no observation was used."
    ),
    "auth": "MOSDAC authentication failed; no observation was used.",
    "download": "MOSDAC scene download failed; no observation was used.",
    "network": "MOSDAC service could not be reached; no observation was used.",
    "search": "MOSDAC search failed; no observation was used.",
    "rate_limited": "MOSDAC download limit was reached; no observation was used.",
    "not_released": (
        "The MOSDAC product for a candidate scene is not released yet; "
        "no observation was used."
    ),
    "library": (
        "The server NetCDF reader (netCDF4) is unavailable; no observation was "
        "used."
    ),
}


class MosdacError(Exception):
    """Workflow failure carrying a stable, frontend-safe reason key.

    ``detail`` is server-side only and must never be shown to users because it
    may contain raw server responses.
    """

    def __init__(self, reason, detail=""):
        super().__init__(detail or reason)
        self.reason = reason
        self.detail = str(detail)[:300]


def failure_message(reason):
    """Concise user-facing text for a failure reason (never contains secrets)."""
    if reason in FAILURE_MESSAGES:
        return FAILURE_MESSAGES[reason]
    return FAILURE_MESSAGES["mixed"]


def _http_timeout(base=None):
    try:
        value = float(base if base is not None
                      else os.environ.get("SATELLITE_HTTP_TIMEOUT", "8") or 8)
    except (TypeError, ValueError):
        value = 8.0
    return max(value, 1.0)
def get_token(username, password, timeout=15.0):
    """POST credentials to mdapi's gettoken endpoint (mdapi.get_token logic)."""
    try:
        response = requests.post(
            TOKEN_URL, json={"username": username, "password": password}, timeout=timeout
        )
    except requests.RequestException as exc:
        raise MosdacError("network", type(exc).__name__)
    if response.status_code in (400, 401):
        # mdapi treats 400/401 as invalid credentials; the body is never surfaced.
        raise MosdacError("auth", f"token endpoint HTTP {response.status_code}")
    if response.status_code >= 500:
        raise MosdacError("network", f"token endpoint HTTP {response.status_code}")
    try:
        payload = response.json()
    except ValueError as exc:
        raise MosdacError("auth", f"token response not JSON: {exc}")
    access_token = payload.get("access_token")
    refresh = payload.get("refresh_token")
    if not access_token:
        raise MosdacError("auth", "token response missing access_token")
    return {"access_token": access_token, "refresh_token": refresh}


def refresh_access_token(refresh_token, timeout=15.0):
    """mdapi.refresh_access_token logic (refresh-token endpoint)."""
    try:
        response = requests.post(
            REFRESH_URL, json={"refresh_token": refresh_token}, timeout=timeout
        )
    except requests.RequestException as exc:
        raise MosdacError("network", type(exc).__name__)
    if response.status_code >= 400:
        raise MosdacError("auth", f"refresh endpoint HTTP {response.status_code}")
    try:
        payload = response.json()
    except ValueError as exc:
        raise MosdacError("auth", f"refresh response not JSON: {exc}")
    if not payload.get("access_token"):
        raise MosdacError("auth", "refresh response missing access_token")
    return payload


def logout(username, timeout=5.0):
    """Best-effort session termination (mdapi.logout logic, single attempt)."""
    try:
        requests.post(LOGOUT_URL, json={"username": username}, timeout=timeout)
    except requests.RequestException:
        pass


def search_scenes(dataset_id, latitude, longitude, timeout=8.0):
    """mdapi.search_results request shape: GET datasets.json with bbox window.

    Returns [{"identifier", "record_id", "prod_date"}] newest-first. Raises
    MosdacError on network/HTTP/JSON failure. Search needs no credentials
    (matches mdapi, which searches before logging in).
    """
    pad = BBOX_PAD_DEG
    params = {
        "datasetId": dataset_id,
        "startTime": (datetime.utcnow() - timedelta(days=SEARCH_WINDOW_DAYS)).strftime("%Y-%m-%d"),
        "endTime": datetime.utcnow().strftime("%Y-%m-%d"),
        "count": SEARCH_COUNT,
        "boundingBox": (
            f"{longitude - pad},{latitude - pad},"
            f"{longitude + pad},{latitude + pad}"
        ),
    }
    try:
        response = requests.get(SEARCH_URL, params=params, timeout=_http_timeout(timeout))
    except requests.RequestException as exc:
        raise MosdacError("network", type(exc).__name__)
    if response.status_code != 200:
        raise MosdacError("search", f"search HTTP {response.status_code}")
    try:
        payload = response.json()
    except ValueError as exc:
        raise MosdacError("search", f"search response not JSON: {exc}")
    scenes = []
    for entry in payload.get("entries") or []:
        if not isinstance(entry, dict):
            continue
        identifier = entry.get("identifier")
        record_id = entry.get("id")
        if not identifier or record_id is None:
            continue
        scenes.append({
            "identifier": str(identifier),
            "record_id": record_id,
            "prod_date": entry.get("updated"),
        })
    return scenes
def scene_folder(dataset_id, prod_date):
    """mdapi download_data() date structure: downloads/<datasetId>/<YYYY>/<DDMON>/."""
    folder = os.path.join(DOWNLOAD_ROOT, dataset_id)
    if prod_date:
        try:
            date_obj = datetime.strptime(prod_date, "%Y-%m-%dT%H:%M:%SZ")
        except (TypeError, ValueError):
            date_obj = None
        if date_obj:
            folder = os.path.join(
                folder,
                date_obj.strftime("%Y"),
                f"{date_obj.strftime('%d')}{date_obj.strftime('%b').upper()}",
            )
    return folder


def discard_unreadable_scene(path):
    """Remove a cached scene that failed NetCDF validation.

    A truncated or corrupt file must not stay in the cache.  ``download_scene``
    short-circuits on any existing file, so a single bad download would
    otherwise be served forever and the field could never obtain a real
    observation again.  Deleting it lets the next run re-download the scene.
    Returns True when a file was actually removed.
    """
    if not path:
        return False
    try:
        if not os.path.isfile(path):
            return False
        os.remove(path)
        return True
    except OSError:
        return False


def cached_scene_file(dataset_id, scene):
    """Path of a previously downloaded scene, when present (validated later)."""
    ident = scene.get("identifier") or ""
    if not ident:
        return None
    path = os.path.join(scene_folder(dataset_id, scene.get("prod_date")), ident)
    if os.path.isfile(path):
        return path
    base_dataset = os.path.join(DOWNLOAD_ROOT, dataset_id)
    if os.path.isdir(base_dataset):
        for root, _, files in os.walk(base_dataset):
            if ident in files:
                p = os.path.join(root, ident)
                if os.path.isfile(p):
                    return p
    return None


def download_scene(tokens, dataset_id, scene, timeout=30.0):
    """mdapi.download_data logic: Bearer GET download?id=<record>, stream to disk.

    Returns the local file path. Raises MosdacError with reason
    ``token_expired`` (caller may refresh once), ``not_released``,
    ``rate_limited``, ``download`` or ``network``.
    """
    folder = scene_folder(dataset_id, scene.get("prod_date"))
    os.makedirs(folder, exist_ok=True)
    file_path = os.path.join(folder, scene["identifier"])
    if os.path.isfile(file_path):
        return file_path
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}
    try:
        response = requests.get(
            DOWNLOAD_URL,
            headers=headers,
            params={"id": scene["record_id"]},
            stream=True,
            timeout=_http_timeout(timeout),
        )
    except requests.RequestException as exc:
        raise MosdacError("network", type(exc).__name__)
    if response.status_code == 401:
        raise MosdacError("token_expired", "download HTTP 401")
    if response.status_code == 404:
        raise MosdacError("not_released", "download HTTP 404")
    if response.status_code == 429:
        raise MosdacError("rate_limited", "download HTTP 429")
    if response.status_code >= 400:
        raise MosdacError("download", f"download HTTP {response.status_code}")
    content_disposition = response.headers.get("Content-Disposition") or ""
    if "filename=" not in content_disposition:
        raise MosdacError("download", "file not available on server")
    tmp_path = file_path + ".part"
    try:
        with open(tmp_path, "wb") as handle:
            for chunk in response.iter_content(chunk_size=1048576):
                if chunk:
                    handle.write(chunk)
    except (requests.RequestException, OSError) as exc:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass
        raise MosdacError("download", type(exc).__name__)
    os.replace(tmp_path, file_path)
    return file_path


def scene_observed_at(identifier, prod_date=None):
    """Acquisition time as ISO-Z, preferring the timestamp embedded in the name."""
    match = re.search(r"_(\d{4})(\d{2})(\d{2})_(\d{2})(\d{2})(\d{2})_", identifier or "")
    if match:
        parts = match.groups()
        return f"{parts[0]}-{parts[1]}-{parts[2]}T{parts[3]}:{parts[4]}:{parts[5]}Z"
    if prod_date and re.match(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$", str(prod_date)):
        return str(prod_date)
    return None


def extract_evi_observation(file_path, latitude, longitude):
    """Validate one MOSDAC E06OCM_L2C_LAC_EV NetCDF and read the nearest EVI pixel.

    Safety rules (matches check_evi_coverage.py and the verified workflow):
    actual lat/lon coverage is verified first; corrupted/HDF-broken files are
    skipped; masked values, dataset fill values (e.g. -999) and NaN are never
    converted to zero or any substitute. Raises MosdacError with reason
    file_invalid | unsupported | no_cover | no_valid_pixel | library.
    """
    try:
        import netCDF4
    except ImportError as exc:
        raise MosdacError("library", exc)
    try:
        dataset = netCDF4.Dataset(file_path, "r")
    except Exception as exc:  # HDF errors from corrupted/truncated downloads
        raise MosdacError("file_invalid", exc)
    scene = os.path.basename(file_path)
    try:
        variables = dataset.variables
        missing = [name for name in ("latitude", "longitude", "EVI") if name not in variables]
        if missing:
            raise MosdacError("unsupported", f"missing variables: {missing}")

        def _array(name):
            values = variables[name][:]
            if np.ma.isMaskedArray(values):
                values = values.filled(np.nan)
            try:
                return np.asarray(values, dtype=float)
            except (TypeError, ValueError) as exc:
                raise MosdacError("file_invalid", exc)

        lat = _array("latitude")
        lon = _array("longitude")
        if lat.ndim != 1 or lon.ndim != 1 or lat.size == 0 or lon.size == 0:
            raise MosdacError("unsupported", "latitude/longitude are not 1-D grids")
        if not (np.isfinite(lat).any() and np.isfinite(lon).any()):
            raise MosdacError("file_invalid", "latitude/longitude contain no finite values")

        # 1) The scene must really cover the requested field coordinate.
        covers = (
            np.nanmin(lat) <= latitude <= np.nanmax(lat)
            and np.nanmin(lon) <= longitude <= np.nanmax(lon)
        )
        if not covers:
            raise MosdacError(
                "no_cover",
                f"scene extent lat[{np.nanmin(lat)}, {np.nanmax(lat)}] "
                f"lon[{np.nanmin(lon)}, {np.nanmax(lon)}]",
            )

        # 2) Nearest pixel of the rectilinear grid (the verified approach).
        i = int(np.nanargmin(np.abs(lat - float(latitude))))
        j = int(np.nanargmin(np.abs(lon - float(longitude))))
        evi_variable = variables["EVI"]
        sample = evi_variable[i, j]

        # 3) The sample must be real: not masked, not fill, not NaN. Never zero-fill.
        if np.ma.is_masked(sample):
            raise MosdacError("no_valid_pixel", "nearest EVI pixel is masked")
        value = float(np.asarray(sample).astype(float))
        fill = getattr(evi_variable, "_FillValue", None)
        if fill is not None and value == float(fill):
            raise MosdacError("no_valid_pixel", f"nearest EVI pixel equals fill {value}")
        if not np.isfinite(value):
            raise MosdacError("no_valid_pixel", "nearest EVI pixel is NaN")

        return {
            "evi": value,
            "pixel_latitude": float(lat[i]),
            "pixel_longitude": float(lon[j]),
            "scene": scene,
        }
    except MosdacError:
        raise
    except Exception as exc:  # HDF/read failures surface here mid-read
        raise MosdacError("file_invalid", exc)
    finally:
        try:
            dataset.close()
        except Exception:
            pass


def fetch_observation(latitude, longitude, username, password, dataset_id,
                      search_timeout=8.0, max_downloads=1):
    """Run the verified mdapi workflow for one field coordinate.

    Order: search (no auth) -> reuse cached NetCDF files (validated) -> only
    if still needed, authenticate and download at most ``max_downloads`` new
    scene(s). Returns {"ok": True, "observation", "scene_count", "downloaded"}
    or {"ok": False, "reason", "scene_count"}. Never fabricates a value: "ok"
    is True only after a real, validated EVI sample was read from disk.
    """
    reasons = []
    scenes = []
    search_error = None
    try:
        scenes = search_scenes(dataset_id, latitude, longitude, timeout=search_timeout)
    except MosdacError as exc:
        search_error = exc.reason
        reasons.append(exc.reason)
    except Exception:
        search_error = "search"
        reasons.append("search")

    # Pass 1: reuse already downloaded scenes from search results (validated before any use).
    for scene in scenes:
        path = cached_scene_file(dataset_id, scene)
        if not path:
            continue
        try:
            observation = extract_evi_observation(path, latitude, longitude)
        except MosdacError as exc:
            reasons.append(exc.reason)
            if exc.reason == "file_invalid":
                discard_unreadable_scene(path)
            continue
        observation.update({
            "observed_at": scene_observed_at(scene["identifier"], scene.get("prod_date")),
            "record_id": scene.get("record_id"),
            "dataset": dataset_id,
            "requested_latitude": float(latitude),
            "requested_longitude": float(longitude),
        })
        return {"ok": True, "observation": observation, "scene_count": len(scenes),
                "downloaded": False}

    # Pass 1b: Search all verified local NetCDF files in downloads/dataset_id for coverage.
    base_dataset = os.path.join(DOWNLOAD_ROOT, dataset_id)
    if os.path.isdir(base_dataset):
        for root, _, files in os.walk(base_dataset):
            for fname in sorted(files, reverse=True):
                if not fname.endswith(".nc"):
                    continue
                path = os.path.join(root, fname)
                try:
                    observation = extract_evi_observation(path, latitude, longitude)
                except MosdacError as exc:
                    reasons.append(exc.reason)
                    if exc.reason == "file_invalid":
                        discard_unreadable_scene(path)
                    continue
                observation.update({
                    "observed_at": scene_observed_at(fname, None),
                    "record_id": None,
                    "dataset": dataset_id,
                    "requested_latitude": float(latitude),
                    "requested_longitude": float(longitude),
                })
                return {"ok": True, "observation": observation, "scene_count": len(scenes) or 1,
                        "downloaded": False}

    if not scenes and search_error:
        return {"ok": False, "reason": _final_reason(reasons), "scene_count": 0}
    if not scenes:
        return {"ok": False, "reason": "no_scene", "scene_count": 0}

    # Pass 2: fetch at most max_downloads uncached candidate(s), cache first.
    tokens = None
    downloaded = 0
    try:
        for scene in scenes:
            if downloaded >= max_downloads:
                break
            if cached_scene_file(dataset_id, scene):
                continue  # already examined (and failed) in pass 1
            try:
                if tokens is None:
                    tokens = get_token(username, password)
                try:
                    path = download_scene(tokens, dataset_id, scene)
                except MosdacError as exc:
                    if exc.reason != "token_expired":
                        raise
                    tokens = refresh_access_token(tokens["refresh_token"])
                    path = download_scene(tokens, dataset_id, scene)
                downloaded += 1
                try:
                    observation = extract_evi_observation(path, latitude, longitude)
                except MosdacError as exc:
                    # A scene that just failed validation is not a usable cache
                    # entry; drop it so a retry can fetch a complete file.
                    if exc.reason == "file_invalid":
                        discard_unreadable_scene(path)
                    raise
            except MosdacError as exc:
                reasons.append("auth" if exc.reason == "token_expired" else exc.reason)
                if exc.reason in ("auth", "token_expired", "rate_limited", "network", "not_released"):
                    break
                continue
            observation.update({
                "observed_at": scene_observed_at(scene["identifier"], scene.get("prod_date")),
                "record_id": scene["record_id"],
                "dataset": dataset_id,
                "requested_latitude": float(latitude),
                "requested_longitude": float(longitude),
            })
            return {"ok": True, "observation": observation, "scene_count": len(scenes),
                    "downloaded": True}
    finally:
        if tokens is not None:
            logout(username)

    return {"ok": False, "reason": _final_reason(reasons), "scene_count": len(scenes)}


def _final_reason(reasons):
    """Pick the most informative truthful reason from the pass failures."""
    unique = set(reasons)
    if not unique:
        return "no_scene"
    if "no_valid_pixel" in unique:
        return "no_valid_pixel"
    blocked = unique & {"auth", "rate_limited", "download", "network"}
    if blocked:
        return sorted(blocked)[0]
    if unique == {"no_cover"}:
        return "no_cover"
    if "no_cover" in unique and unique & {"file_invalid", "unsupported"}:
        return "mixed"
    if "unsupported" in unique:
        return "unsupported"
    if unique <= {"file_invalid"}:
        return "corrupted"
    return "mixed"
