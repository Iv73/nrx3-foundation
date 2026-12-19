namespace Good.Core.Orders;

/// <summary>Quantity ordered per product, across several orders.</summary>
/// <param name="Sku">The product's stock-keeping unit.</param>
/// <param name="TotalQuantity">Units ordered, all orders together.</param>
public sealed record OrderSummary(string Sku, int TotalQuantity)
{
    /// <summary>Sums the quantities of each product over the orders that are not cancelled.</summary>
    /// <param name="orders">The orders.</param>
    /// <returns>One summary per product, by descending quantity.</returns>
    public static IReadOnlyList<OrderSummary> ByProduct(IEnumerable<Order> orders)
    {
        IEnumerable<OrderSummary> summaries =
            from order in orders
            where order.Status != OrderStatus.Cancelled
            from line in order.Lines
            group line by line.Sku into productLines
            select new OrderSummary(productLines.Key, productLines.Sum(line => line.Quantity));

        return [.. summaries.OrderByDescending(summary => summary.TotalQuantity)];
    }
}
