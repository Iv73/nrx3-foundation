using Good.Api.Orders;
using Good.Core.Orders;

WebApplicationBuilder builder = WebApplication.CreateBuilder(args);
builder.Services.AddSingleton<IOrderRepository, InMemoryOrderRepository>();
builder.Services.AddScoped<OrderService>();
builder.Services.AddControllers();

WebApplication app = builder.Build();
app.MapOrderEndpoints();
app.MapControllers();
await app.RunAsync();

