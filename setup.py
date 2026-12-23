import os
import re
from glob import glob
from sysconfig import get_config_var
from setuptools import Extension, setup


kwds = {}
kwds['long_description'] = open('README.rst').read()

# Read version from correction.c
pat = re.compile(r'#define\s+CORRECTION_VERSION\s+"(\S+)"', re.M)
data = open('correction.c').read()
kwds['version'] = pat.search(data).group(1)

rust_lib = os.environ.get("LIBCORRECT_RUST_LIB", "").strip()
extra_objects = []
libraries = []
library_dirs = []
runtime_library_dirs = []

if rust_lib:
    if os.path.isdir(rust_lib):
        cand_a = os.path.join(rust_lib, "libcorrect.a")
        cand_so = os.path.join(rust_lib, "libcorrect.so")
        rust_lib = cand_a if os.path.exists(cand_a) else cand_so
    if not os.path.exists(rust_lib):
        raise FileNotFoundError(f"LIBCORRECT_RUST_LIB not found: {rust_lib}")
    sources = ["correction.c"]
    if rust_lib.endswith(".a") or rust_lib.endswith(".lib"):
        extra_objects.append(rust_lib)
    else:
        lib_dir = os.path.dirname(os.path.abspath(rust_lib))
        library_dirs.append(lib_dir)
        runtime_library_dirs.append(lib_dir)
        libraries.append("correct")
else:
    sources = sorted(glob("libcorrect/src/*/*.c"))
    sources.append("correction.c")

headers = sorted(glob("libcorrect/include/**/*.h", recursive=True))

macros = []
if get_config_var("Py_GIL_DISABLED") in (1, "1"):
    macros.append(("Py_GIL_DISABLED", "1"))

setup(
    name = "correction",
    description = "Forward Error Correction - bindings for libcorrect",
    long_description_content_type = "text/x-rst",
    author = "Ilan Schnell",
    author_email = "ilanschnell@gmail.com",
    url = "https://github.com/ilanschnell/correction",
    license = "BSD",
    license_files = ["LICENSE", "libcorrect/LICENSE"],
    python_requires = ">=3.9",
    classifiers = [
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Operating System :: OS Independent",
        "Programming Language :: C",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
        "Programming Language :: Python :: 3.14",
        "Programming Language :: Python :: 3.15",
        "Programming Language :: Python :: Free Threading :: 3 - Stable",
        "Topic :: Utilities",
    ],
    ext_modules=[
        Extension(
            "correction",
            sources = sources,
            include_dirs = ["libcorrect/include"],
            depends = headers,
            define_macros = macros,
            extra_objects = extra_objects,
            libraries = libraries,
            library_dirs = library_dirs,
            runtime_library_dirs = runtime_library_dirs,
        ),
    ],
    py_modules = ["test_correction"],
    install_requires = ["bitarray >=3.4"],
    **kwds
)
