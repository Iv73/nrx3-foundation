using Good.Core.Orders;
using Microsoft.AspNetCore.Mvc;

namespace Good.Api.Orders;

/// <summary>Order queries, as an MVC controller.</summary>
/// <param name="repository">Where orders are stored.</param>
[ApiController]
[Route("api/orders")]
public sealed class OrdersController(IOrderRepository repository) : ControllerBase
{
    /// <summary>Returns one order.</summary>
    /// <param name="id">The order identifier.</param>
    /// <param name="cancellationToken">Cancels the request.</param>
    /// <returns>The order, or 404 when it does not exist.</returns>
    [HttpGet("{id:guid}")]
    public async Task<ActionResult<OrderView>> GetAsync(Guid id, CancellationToken cancellationToken)
    {
        Order? order = await repository.FindAsync(id, cancellationToken);
        return order is null ? NotFound() : new OrderView(order.Id, order.Status.ToString());
    }
}

/// <summary>An order as the API shows it.</summary>
/// <param name="Id">The order identifier.</param>
/// <param name="Status">The order's state, as text.</param>
public sealed record OrderView(Guid Id, string Status);
