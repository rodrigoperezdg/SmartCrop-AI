# Consulta sobre Intel OpenMP — publicada

Publicada el 12/12/2026 con autorización expresa del desarrollador.

https://github.com/pytorch/pytorch/issues/201968#issuecomment-7644063083

Discusión de procedencia de los binarios Windows de PyTorch.

## Texto publicado

We are auditing a free, open-source AGPL-3.0-only Windows desktop application
using the PyPI torch 2.14.0 wheel. Its `torch/lib/libiomp5md.dll` has SHA-256
`de6d18b2dec5811f7932950282a4c8218c5f287db04ff320dcbaa74733d6fcce` and
FileVersion `20260213`. It is byte-identical to the DLL in Intel's
`intel-openmp` 2026.1.2 Windows x64 wheel (wheel SHA-256
`c5fd1bfb8306f7a21abc7494c700ca117bf4abbde841e48b263904ac50b1d694`).

That Intel wheel contains the Intel Developer Tools EULA, August 2024. We did
not find an accompanying exact-file redistribution list or a third-party
designation establishing a different license for this DLL. PyTorch's collected
third-party notices do not appear to cover that Intel EULA.

Could a maintainer provide the authoritative provenance, redistribution
designation and applicable notices/terms for this exact DLL? In particular,
what terms permit downstream redistribution through Microsoft Store as part of
an AGPL application while preserving the rights granted for the application
and its LGPL Qt libraries?

If this DLL requires Intel's proprietary redistribution terms, is there an
official compatible Windows CPU wheel/runtime alternative with an open-source
license? A generic renamed LLVM OpenMP DLL is not an established replacement,
because this `torch_cpu.dll` also imports `_vcomp_*` compatibility functions.

We are holding submission pending clarification. Thank you.
