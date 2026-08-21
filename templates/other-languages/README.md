# Other languages

§10 sets the order of precedence for languages without a dedicated section:

1. **The language's dominant community standard.**
2. **The universal standards in §3**, which apply unchanged.
3. **Consistency with existing code in the repository**, which beats personal
   preference.

Before introducing a new language into APPN's stack, raise it with the technical
lead. Every additional language is an ongoing maintenance and hiring commitment.

The configs here are starting points that satisfy (1) while wiring in the §3
requirements — line length, CI-fails-on-lint, no dead code.

| Language | Formatter | Linter | Config here |
|---|---|---|---|
| Go | `gofmt` / `gofumpt` | `golangci-lint` | `.golangci.yml` |
| Rust | `rustfmt` | Clippy | `rustfmt.toml`, `clippy.toml` |
| Java | Google Java Format | Checkstyle | `.editorconfig` block below |
| C# | `dotnet format` | Roslyn analysers | `.editorconfig` block below |

## Java

Google Java Style, enforced by `google-java-format` and Checkstyle. Both are
configured through the build tool rather than a standalone file:

```xml
<!-- Maven: Spotless applies google-java-format on `mvn spotless:apply` -->
<plugin>
  <groupId>com.diffplug.spotless</groupId>
  <artifactId>spotless-maven-plugin</artifactId>
  <configuration>
    <java>
      <googleJavaFormat><style>GOOGLE</style></googleJavaFormat>
      <removeUnusedImports/>
    </java>
  </configuration>
</plugin>
```

CI runs `mvn spotless:check checkstyle:check` before tests, and fails the build
on any finding (§3.11).

## C#

`dotnet format` reads `.editorconfig`, so the formatter config is the same file
every other language uses:

```ini
[*.cs]
indent_size = 4
dotnet_sort_system_directives_first = true
csharp_new_line_before_open_brace = all
dotnet_diagnostic.CA2007.severity = error   # ConfigureAwait on every await
dotnet_analyzer_diagnostic.category-security.severity = error
```

Add `<TreatWarningsAsErrors>true</TreatWarningsAsErrors>` and
`<EnableNETAnalyzers>true</EnableNETAnalyzers>` to `Directory.Build.props` so
warnings block the build rather than scrolling past (§3.11).

## MATLAB

Follow MathWorks style guidance. MATLAB has no widely-adopted auto-formatter, so
the §2.5 "automate the boring rules" principle cannot fully apply — which is a
reason to prefer Python for anything that will outlive the analysis it was
written for. Where MATLAB is required, run the Code Analyzer (`checkcode`) in CI
and treat its messages as errors.
