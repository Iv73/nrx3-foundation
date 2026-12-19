using Good.Core.Orders;

namespace Good.Core.Pricing;

/// <summary>Computes order totals, including the bulk discount.</summary>
public static class PriceCalculator
{
    /// <summary>Quantity of one product from which the bulk discount applies.</summary>
    public const int BulkQuantityThreshold = 10;

    /// <summary>Share of the line price removed by the bulk discount.</summary>
    public const decimal BulkDiscountRate = 0.10m;

    private const int CurrencyDecimals = 2;

    /// <summary>Computes the total price of an order, rounded to the cent.</summary>
    /// <param name="lines">The order lines.</param>
    /// <returns>The total, after bulk discounts.</returns>
    public static decimal Total(IEnumerable<OrderLine> lines)
    {
        ArgumentNullException.ThrowIfNull(lines);
        decimal total = lines.Sum(LineTotal);
        return Math.Round(total, CurrencyDecimals, MidpointRounding.AwayFromZero);
    }

    private static decimal LineTotal(OrderLine line)
    {
        decimal gross = line.UnitPrice * line.Quantity;
        return QualifiesForBulkDiscount(line) ? gross * (1 - BulkDiscountRate) : gross;
    }

    private static bool QualifiesForBulkDiscount(OrderLine line) => line.Quantity >= BulkQuantityThreshold;
}
