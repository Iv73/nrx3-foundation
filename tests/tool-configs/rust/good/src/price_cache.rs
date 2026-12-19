//! Unit prices shared between threads.

use std::collections::HashMap;
use std::sync::{Arc, Mutex};

use crate::money::Cents;

/// Unit prices by SKU, shared between the threads that price orders.
#[derive(Debug, Clone, Default)]
pub struct PriceCache {
    prices: Arc<Mutex<HashMap<String, Cents>>>,
}

impl PriceCache {
    /// Records the unit price of a SKU, replacing any previous price.
    ///
    /// # Panics
    ///
    /// Panics if another thread panicked while holding the cache lock.
    pub fn set(&self, sku: &str, price: Cents) {
        self.lock().insert(sku.to_owned(), price);
    }

    /// Returns the unit price of a SKU, or `None` when the SKU is unknown.
    ///
    /// # Panics
    ///
    /// Panics if another thread panicked while holding the cache lock.
    #[must_use]
    pub fn price(&self, sku: &str) -> Option<Cents> {
        self.lock().get(sku).copied()
    }

    fn lock(&self) -> std::sync::MutexGuard<'_, HashMap<String, Cents>> {
        self.prices
            .lock()
            .expect("price cache lock poisoned: a writer panicked mid-update")
    }
}

#[cfg(test)]
mod tests {
    use std::thread;

    use super::*;

    #[test]
    fn price_set_in_another_thread_is_visible() {
        let cache = PriceCache::default();
        let writer = cache.clone();
        thread::spawn(move || writer.set("A", Cents::new(5)))
            .join()
            .unwrap();
        assert_eq!(cache.price("A"), Some(Cents::new(5)));
    }

    #[test]
    fn unknown_sku_has_no_price() {
        assert_eq!(PriceCache::default().price("missing"), None);
    }
}
