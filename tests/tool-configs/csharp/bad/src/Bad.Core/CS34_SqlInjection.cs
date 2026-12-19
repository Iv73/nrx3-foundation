// Expect: CA2100 (CS-34)
using System.Data.Common;

namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class CS34SqlInjection
{
    /// <summary>Fixture.</summary>
    /// <param name="command">Command.</param>
    /// <param name="name">Customer name typed by the user.</param>
    public static void Prepare(DbCommand command, string name)
    {
        ArgumentNullException.ThrowIfNull(command);
        command.CommandText = "SELECT id FROM customer WHERE name = '" + name + "'";
    }
}
