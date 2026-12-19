namespace Good.Core.Orders;

/// <summary>Delivery options a customer can combine.</summary>
[Flags]
public enum DeliveryOptions
{
    /// <summary>Standard delivery.</summary>
    None = 0,

    /// <summary>Gift wrapping.</summary>
    GiftWrap = 1,

    /// <summary>Signature required on delivery.</summary>
    Signature = 2,

    /// <summary>Delivered on a Saturday.</summary>
    Saturday = 4,
}
