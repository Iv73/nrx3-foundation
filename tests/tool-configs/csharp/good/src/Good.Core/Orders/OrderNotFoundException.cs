namespace Good.Core.Orders;

/// <summary>Thrown when an operation targets an order that does not exist.</summary>
public sealed class OrderNotFoundException : Exception
{
    /// <summary>Initializes a new instance of the <see cref="OrderNotFoundException"/> class.</summary>
    public OrderNotFoundException()
    {
    }

    /// <summary>Initializes a new instance of the <see cref="OrderNotFoundException"/> class.</summary>
    /// <param name="message">The error message.</param>
    public OrderNotFoundException(string message)
        : base(message)
    {
    }

    /// <summary>Initializes a new instance of the <see cref="OrderNotFoundException"/> class.</summary>
    /// <param name="message">The error message.</param>
    /// <param name="innerException">The exception that caused this one.</param>
    public OrderNotFoundException(string message, Exception innerException)
        : base(message, innerException)
    {
    }
}
