namespace FiresideEditorial.Services;

/// <summary>
/// Content files carry the placeholder Amazon tag "YOUR-TAG-20". The real tag lives in
/// config (Affiliate:AmazonTag, e.g. the Azure app setting Affiliate__AmazonTag), so going
/// live with Amazon Associates is one setting change, not an edit to hundreds of links.
/// </summary>
public class AffiliateLinks
{
    public const string Placeholder = "YOUR-TAG-20";
    private readonly string? _tag;

    public AffiliateLinks(IConfiguration config)
    {
        var tag = config["Affiliate:AmazonTag"]?.Trim();
        _tag = string.IsNullOrEmpty(tag) || tag == Placeholder ? null : tag;
    }

    public bool IsConfigured => _tag is not null;

    /// <summary>Swap the placeholder tag for the configured one in raw JSON text.</summary>
    public string Apply(string json) => _tag is null ? json : json.Replace(Placeholder, _tag);
}
