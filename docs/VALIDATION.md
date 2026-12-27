# Validation

The scientific requirements and interface design are defined. Model implementations and physical validation are planned.

| Qualification | Evidence |
| --- | --- |
| Contract tests | Valid and invalid inputs, units, dimensions and schema compatibility. |
| Numerical checks | Explicit reference equations or calculations, independent fixtures and tolerances. |
| Integration | Versioned dependencies and reproducible end-to-end examples. |
| Performance | Input size, CPU/GPU model, wall time, peak memory, precision and scaling. |
| Release | Linux installation, artifact integrity and documented limitations. |

## Domain-specific checks

- COS-01: Specify frequency axes, spectral quantities, transfer conventions and cosmological parameter metadata.
- COS-02: Implement models for documented physical mechanisms, with explicit assumptions and verified reference equations.
- COS-03: Test normalization, units, limiting cases, parameter boundaries and numerical integration.
- COS-04: Provide vectorized evaluation, optional compiled acceleration and reproducible parameter sweeps.
- COS-05: Deliver independent examples, CLI, wheel and Conda qualification.

Scientific results and performance targets are not established by documentation or contract tests alone.
