//! Prices a whole order through the public API.

use nrx3_rust_good::{Cents, DiscountPolicy, Order, PriceCache};

#[test]
fn order_total_uses_cached_prices() {
    let cache = PriceCache::default();
    cache.set("A", Cents::new(300));
    let mut order = Order::new(DiscountPolicy::None);
    let line = format!("A;2;{}", cache.price("A").unwrap().value());
    order.add_line(line.parse().unwrap());
    assert_eq!(order.total(), Some(Cents::new(600)));
}
