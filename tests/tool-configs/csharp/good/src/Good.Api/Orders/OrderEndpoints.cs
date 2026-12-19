using Good.Core.Orders;
using Microsoft.AspNetCore.Http.HttpResults;

namespace Good.Api.Orders;

/// <summary>HTTP endpoints for orders.</summary>
internal static partial class OrderEndpoints
{
    public static IEndpointRouteBuilder MapOrderEndpoints(this IEndpointRouteBuilder routes)
    {
        RouteGroupBuilder orders = routes.MapGroup("/orders");
        orders.MapPost("/{id:guid}/cancel", CancelAsync);
        return routes;
    }

    private static async Task<Results<Ok<Order>, NotFound, Conflict<string>>> CancelAsync(
        Guid id,
        OrderService service,
        ILogger<OrderService> logger,
        CancellationToken cancellationToken)
    {
        try
        {
            Order cancelled = await service.CancelAsync(id, cancellationToken);
            LogOrderCancelled(logger, id);
            return TypedResults.Ok(cancelled);
        }
        catch (OrderNotFoundException)
        {
            return TypedResults.NotFound();
        }
        catch (InvalidOperationException error)
        {
            return TypedResults.Conflict(error.Message);
        }
    }

    [LoggerMessage(Level = LogLevel.Information, Message = "Order {OrderId} cancelled")]
    private static partial void LogOrderCancelled(ILogger logger, Guid orderId);
}
