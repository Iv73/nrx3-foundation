// Expect: S1192 (CQ-23): reported from the fourth occurrence of the same literal
namespace Bad.Core;

/// <summary>Fixture.</summary>
public static class CQ23DuplicatedString
{
    /// <summary>Fixture.</summary>
    /// <param name="prefix">Prefix.</param>
    /// <returns>Message.</returns>
    public static string Refused(string prefix) => prefix + "Payment refused by the bank";

    /// <summary>Fixture.</summary>
    /// <param name="amount">Amount.</param>
    /// <returns>Message.</returns>
    public static string RefusedAmount(decimal amount) => "Payment refused by the bank" + amount;

    /// <summary>Fixture.</summary>
    /// <param name="reason">Reason.</param>
    /// <returns>Message.</returns>
    public static string RefusedBecause(string reason) => "Payment refused by the bank" + reason;

    /// <summary>Fixture.</summary>
    /// <param name="code">Bank code.</param>
    /// <returns>Message.</returns>
    public static string RefusedWithCode(int code) => "Payment refused by the bank" + code;
}
