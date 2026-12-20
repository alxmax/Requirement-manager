//! Optional kernels. The Python engine owns configuration, paths and verdicts.
use pyo3::prelude::*;
mod scanner;
mod similarity;
mod text;

#[pymodule]
fn _reqmap_native(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add("API_VERSION", 1)?;
    m.add_class::<similarity::Index>()?;
    m.add_function(wrap_pyfunction!(text::body_lines, m)?)?;
    m.add_function(wrap_pyfunction!(text::criteria, m)?)?;
    m.add_function(wrap_pyfunction!(scanner::scan_lines, m)?)?;
    m.add_function(wrap_pyfunction!(scanner::design_mask, m)?)?;
    Ok(())
}
