// SPDX-License-Identifier: GPL-3.0-only
use gw_cosmology_kernels as kernels;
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
fn conversion(result:Result<f64,kernels::Error>) -> PyResult<f64> {
    result.map_err(|e|PyValueError::new_err(format!("background conversion: {e:?}")))
}
#[pyfunction]
fn omega_to_strain_psd(frequency_hz:f64,omega:f64,hubble_s_inv:f64) -> PyResult<f64> {
    conversion(kernels::omega_to_strain(frequency_hz,omega,hubble_s_inv))
}
#[pyfunction]
fn strain_psd_to_omega(frequency_hz:f64,strain_psd:f64,hubble_s_inv:f64) -> PyResult<f64> {
    conversion(kernels::strain_to_omega(frequency_hz,strain_psd,hubble_s_inv))
}
#[pyfunction]
fn omega_to_characteristic_strain(frequency_hz:f64,omega:f64,hubble_s_inv:f64) -> PyResult<f64> {
    conversion(kernels::omega_to_characteristic(frequency_hz,omega,hubble_s_inv))
}
#[pyfunction]
fn characteristic_strain_to_omega(frequency_hz:f64,characteristic_strain:f64,hubble_s_inv:f64) -> PyResult<f64> {
    conversion(kernels::characteristic_to_omega(frequency_hz,characteristic_strain,hubble_s_inv))
}
#[pyfunction]
fn strain_psd_to_characteristic_strain(frequency_hz:f64,strain_psd:f64) -> PyResult<f64> {
    conversion(kernels::strain_to_characteristic(frequency_hz,strain_psd))
}
#[pyfunction]
fn characteristic_strain_to_strain_psd(frequency_hz:f64,characteristic_strain:f64) -> PyResult<f64> {
    conversion(kernels::characteristic_to_strain(frequency_hz,characteristic_strain))
}
#[pymodule]
fn gw_cosmology_native(module:&Bound<'_,PyModule>) -> PyResult<()> {
    module.add_function(wrap_pyfunction!(phase_transition_spectrum,module)?)?;
    module.add_function(wrap_pyfunction!(omega_to_strain_psd,module)?)?;
    module.add_function(wrap_pyfunction!(strain_psd_to_omega,module)?)?;
    module.add_function(wrap_pyfunction!(omega_to_characteristic_strain,module)?)?;
    module.add_function(wrap_pyfunction!(characteristic_strain_to_omega,module)?)?;
    module.add_function(wrap_pyfunction!(strain_psd_to_characteristic_strain,module)?)?;
    module.add_function(wrap_pyfunction!(characteristic_strain_to_strain_psd,module)?)?;
    Ok(())
}
