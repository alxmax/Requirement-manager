// implements: ARCH-SIMILAR-016
//! Sparse cosine prefilter. Rows are ordered like the caller's document ids.
//! Keep Python as the authority for exact scores, ties and threshold decisions.
use pyo3::prelude::*;
use rayon::prelude::*;
use std::collections::HashMap;

type Row = Vec<(usize, f64)>;

#[pyclass(frozen)]
pub struct Index {
    rows: Vec<Row>,
    postings: Vec<Row>,
    norms: Vec<f64>,
    max_terms: usize,
}

#[pymethods]
impl Index {
    #[new]
    fn new(vectors: Vec<HashMap<String, f64>>) -> Self {
        let mut terms = HashMap::new();
        let mut postings: Vec<Row> = Vec::new();
        let mut rows = Vec::new();
        let mut norms = Vec::new();
        let mut max_terms = 0;
        for (i, vector) in vectors.into_iter().enumerate() {
            max_terms = max_terms.max(vector.len());
            let mut row = Vec::with_capacity(vector.len());
            let mut norm = 0.0;
            for (term, weight) in vector {
                let t = *terms.entry(term).or_insert_with(|| {
                    postings.push(Vec::new());
                    postings.len() - 1
                });
                postings[t].push((i, weight));
                row.push((t, weight));
                norm += weight * weight;
            }
            rows.push(row);
            norms.push(norm.sqrt());
        }
        Self {
            rows,
            postings,
            norms,
            max_terms,
        }
    }

    /// Return only the upper triangle in bounded batches. For search the first
    /// row is the query and the caller requests exactly one row.
    fn candidates(
        &self,
        py: Python<'_>,
        start: usize,
        count: usize,
        floor: f64,
    ) -> Vec<Vec<usize>> {
        let end = start.saturating_add(count).min(self.rows.len());
        py.detach(|| {
            if self.rows.len() < 512 || count == 1 {
                (start..end).map(|i| self.hits(i, floor)).collect()
            } else {
                (start..end)
                    .into_par_iter()
                    .map(|i| self.hits(i, floor))
                    .collect()
            }
        })
    }
}

impl Index {
    fn hits(&self, i: usize, floor: f64) -> Vec<usize> {
        if floor <= 0.0 {
            return (i + 1..self.rows.len()).collect();
        }
        let mut dots = vec![0.0; self.rows.len()];
        let mut seen = Vec::new();
        for &(t, x) in &self.rows[i] {
            let list = &self.postings[t];
            for &(j, y) in &list[list.partition_point(|&(j, _)| j <= i)..] {
                if dots[j] == 0.0 {
                    seen.push(j);
                }
                dots[j] += x * y;
            }
        }
        // TF-IDF weights are positive. Allow for different summation orders in
        // both norms and the dot product, including an exact threshold tie.
        let margin = 16.0 * f64::EPSILON * (self.max_terms + 1) as f64;
        seen.retain(|&j| dots[j] / (self.norms[i] * self.norms[j]) + margin >= floor);
        seen.sort_unstable();
        seen
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn includes_ties_skips_disjoint_and_never_repeats() {
        let a = HashMap::from([("a".into(), 1.), ("b".into(), 3.)]);
        let idx = Index::new(vec![
            a.clone(),
            HashMap::new(),
            a,
            HashMap::from([("c".into(), 1.)]),
        ]);
        assert_eq!(idx.hits(0, 1.0), vec![2]);
        assert_eq!(idx.hits(1, 0.0), vec![2, 3]);
        assert!(idx.hits(2, 0.1).is_empty());
    }
}
