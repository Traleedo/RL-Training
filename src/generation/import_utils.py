"""依赖探测。参考 TRL ``trl/import_utils.py``，只保留本项目用到的。"""
import importlib
import importlib.metadata
import importlib.util
import warnings

from packaging.version import Version

__all__ = ["is_package_available", "is_requests_available", "is_vllm_available"]


def is_package_available(pkg_name: str, return_version: bool = False) -> bool | tuple[bool, str]:
    spec = importlib.util.find_spec(pkg_name)
    package_exists = spec is not None
    package_version = "N/A"
    if package_exists and return_version:
        try:
            # importlib.metadata works with the distribution name, up to `_` vs `-` which
            # importlib.metadata normalizes (e.g. `liger_kernel`/`liger-kernel`)
            package_version = importlib.metadata.version(pkg_name)
        except importlib.metadata.PackageNotFoundError:
            # Cannot find the metadata (e.g. editable install): import directly
            package = importlib.import_module(pkg_name)
            package_version = getattr(package, "__version__", "N/A")
    if return_version:
        return package_exists, package_version
    return package_exists


def is_requests_available() -> bool:
    return is_package_available("requests")


def is_vllm_available(min_version: str | None = None) -> bool:
    _vllm_available, _vllm_version = is_package_available("vllm", return_version=True)
    if _vllm_available:
        # Use base_version to drop any local segment (e.g. the "+cu129" in "0.24.0+cu129"), which
        # PEP 440 orders above the plain release and would otherwise fail the upper-bound check.
        _vllm_base_version = Version(Version(_vllm_version).base_version)
        if not (Version("0.23.0") <= _vllm_base_version < Version("0.35.0")):
            warnings.warn(
                f"vLLM generation is tested with vLLM versions from 0.23.0 to 0.34.x. You have "
                f"version {_vllm_version} installed. We recommend installing a supported version "
                "to avoid compatibility issues.",
                stacklevel=2,
            )
        if min_version is not None and Version(_vllm_version) < Version(min_version):
            return False
    return _vllm_available
