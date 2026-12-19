namespace Good.Core.Orders;

/// <summary>One product and its quantity in an order.</summary>
public sealed record OrderLine
{
    /// <summary>Gets the product's stock-keeping unit.</summary>
    public required string Sku { get; init; }

    /// <summary>Gets the number of units ordered.</summary>
    public required int Quantity { get; init; }

    /// <summary>Gets the price of one unit, in the order's currency.</summary>
    public required decimal UnitPrice { get; init; }
}
