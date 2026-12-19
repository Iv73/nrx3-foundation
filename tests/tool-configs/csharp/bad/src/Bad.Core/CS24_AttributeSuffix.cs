// Expect: CA1710 (CS-24)
namespace Bad.Core;

/// <summary>Fixture.</summary>
[AttributeUsage(AttributeTargets.Class)]
public sealed class Audited : Attribute
{
}
