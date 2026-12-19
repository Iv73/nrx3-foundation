//! Reads order lines from standard input, one per line, and prints the order total.

use std::io::{self, BufRead};
use std::process::ExitCode;

use nrx3_rust_good::{DiscountPolicy, Order, OrderLine};

fn main() -> ExitCode {
    match run(io::stdin().lock()) {
        Ok(total) => {
            println!("{total}");
            ExitCode::SUCCESS
        }
        Err(message) => {
            eprintln!("error: {message}");
            ExitCode::FAILURE
        }
    }
}

fn run(input: impl BufRead) -> Result<String, String> {
    let mut order = Order::new(DiscountPolicy::None);
    for (index, line) in input.lines().enumerate() {
        let line = line.map_err(|error| format!("cannot read input: {error}"))?;
        let parsed: OrderLine = line
            .parse()
            .map_err(|error| format!("line {}: {error}", index + 1))?;
        order.add_line(parsed);
    }
    let total = order.total().ok_or("the order total is too large")?;
    Ok(total.to_string())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn prints_the_total_of_the_lines() {
        assert_eq!(run("A;2;150\nB;1;5\n".as_bytes()), Ok("$3.05".to_owned()));
    }

    #[test]
    fn reports_the_number_of_the_bad_line() {
        let error = run("A;2;150\nB;x;5\n".as_bytes()).unwrap_err();
        assert!(error.starts_with("line 2:"), "unexpected error: {error}");
    }
}
