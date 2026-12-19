namespace Good.Core.Orders;

/// <summary>Lifecycle state of an order.</summary>
public enum OrderStatus
{
    /// <summary>The order is being filled in by the customer.</summary>
    Draft,

    /// <summary>The customer confirmed the order.</summary>
    Confirmed,

    /// <summary>The order left the warehouse.</summary>
    Shipped,

    /// <summary>The order was cancelled before shipping.</summary>
    Cancelled,
}
