"""Select once per process. No compiler, installer or subprocess at runtime."""
# implements: ARCH-SCAN-002
import os


def _load():
    mode = os.environ.get("REQMAP_BACKEND", "auto").lower()
    if mode == "python":
        return None
    if mode not in ("auto", "rust"):
        raise ValueError("REQMAP_BACKEND must be auto, python or rust")
    try:
        import _reqmap_native as extension
        if getattr(extension, "API_VERSION", None) != 1:
            raise ImportError("incompatible reqmap-native API (expected 1)")
        return extension
    except (ImportError, OSError) as exc:
        if mode == "rust":
            raise ImportError("REQMAP_BACKEND=rust needs reqmap-native API 1") from exc
        return None


core = _load()
