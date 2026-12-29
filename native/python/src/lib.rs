// SPDX-License-Identifier: GPL-3.0-only
use gw_cosmology_kernels::{phase_transition_grid,PhaseTransition};
use pyo3::{exceptions::PyValueError,prelude::*};

#[pyfunction]
fn phase_transition_spectrum(py:Python<'_>, frequencies:Vec<f64>, peak_hz:f64,
    omega_peak:f64, break_ratio:f64, intermediate_slope:f64, hubble_s_inv:f64,
    workers:usize) -> PyResult<Vec<(f64,f64)>> {
    let model=PhaseTransition {peak_hz,omega_peak,break_ratio,intermediate_slope,hubble_s_inv};
    py.allow_threads(move || phase_transition_grid(&frequencies,model,workers))
        .map_err(|e|PyValueError::new_err(format!("native cosmology model: {e:?}")))
}
#[pymodule]
fn gw_cosmology_native(module:&Bound<'_,PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(phase_transition_spectrum,module)?)?;
    Ok(())
}
