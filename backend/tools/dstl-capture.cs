using System.Text.Json;
using Google.Protobuf;
using Sapient.Data;
using SapientServices.Data.Validation;

// The two calls mirror Dstl's SapientServicesValidator.UnitTests.
var validator = new SapientMainMessageValidator();
var messages = new SortedDictionary<string, int>();
var issues = new SortedDictionary<string, Issue>();
var total = 0;
var valid = 0;
var lineNumber = 0;

foreach (var line in File.ReadLines(args[0]))
{
    lineNumber++;
    if (string.IsNullOrWhiteSpace(line))
        continue;

    total++;
    SapientMessage message;
    try
    {
        message = SapientMessage.Parser.ParseJson(line);
    }
    catch (Exception error) when (error is InvalidJsonException or InvalidProtocolBufferException)
    {
        RecordIssue("ProtoJSON." + error.GetType().Name, "");
        continue;
    }

    var kind = message.ContentCase.ToString();
    messages[kind] = messages.GetValueOrDefault(kind) + 1;
    var result = validator.Validate(message);
    if (result.IsValid)
        valid++;
    foreach (var failure in result.Errors)
        RecordIssue($"{failure.PropertyName}.{failure.ErrorCode}", message.NodeId);
}

Console.WriteLine(JsonSerializer.Serialize(new
{
    harnessCommit = args[1],
    scope = "Dstl SapientMainMessageValidator, individual saved messages",
    total,
    parsed = messages.Values.Sum(),
    valid,
    invalid = total - valid,
    messages,
    issues
}, new JsonSerializerOptions { WriteIndented = true, PropertyNamingPolicy = JsonNamingPolicy.CamelCase }));

return total > 0 && valid == total ? 0 : 1;

void RecordIssue(string key, string node)
{
    if (!issues.TryGetValue(key, out var issue))
        issues[key] = issue = new Issue(lineNumber);
    issue.Occurrences++;
    issue.ByNode[node] = issue.ByNode.GetValueOrDefault(node) + 1;
}

record Issue(int FirstLine)
{
    public int Occurrences { get; set; }
    public SortedDictionary<string, int> ByNode { get; } = new();
}
