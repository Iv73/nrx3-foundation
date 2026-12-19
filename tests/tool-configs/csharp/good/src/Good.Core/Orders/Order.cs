namespace Good.Core.Orders;

/// <summary>A customer order.</summary>
/// <param name="Id">The order identifier.</param>
/// <param name="Status">The order's lifecycle state.</param>
/// <param name="Lines">The ordered products.</param>
public sealed record Order(Guid Id, OrderStatus Status, IReadOnlyList<OrderLine> Lines)
{
    /// <summary>Gets a value indicating whether the order can still be cancelled.</summary>
    public bool CanBeCancelled => Status is OrderStatus.Draft or OrderStatus.Confirmed;
}
