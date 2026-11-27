# Auth0 SDK guidance

How to read an Auth0 SDK's own guidance for the version the project uses. Read
it before writing code against the SDK. It matches that version, so it wins
when it disagrees with the Auth0 docs.

## What to read

In each SDK, read what exists, in this order:

1. `AGENTS.md`: where the SDK keeps its skills, docs and migration guide. If
   it points to integration guidance (a flow map, `examples/`), follow it. If
   it points to contributor docs for the SDK's own repo, skip them.
2. `skills/SKILL.md`, then the sub-skill for the task, such as
   `skills/mfa/SKILL.md`. Run each skill's Verify section when you verify.
3. `README.md`, then `EXAMPLES.md` (an index of `examples/*.md`; read the one
   for the task) and `guides/*.md` when a skill points to one. Not every SDK
   has each.
4. For an upgrade: the migration guide, e.g. `V4_MIGRATION_GUIDE.md`.

If the SDK has none of the first two, its README and examples are the
guidance. A skill's `library_version` can be older than the installed version;
the installed version wins, and say so.

## Where to read it

Read from the installed package when it has the files. Otherwise read the
repo at the tag for the installed version. If nothing is installed yet, use
the latest release on the registry (e.g. `info.version` from
`https://pypi.org/pypi/<package>/json`) and say so.

| Ecosystem | Installed version | Installed files |
|---|---|---|
| npm | `node_modules/<package>/package.json` | `node_modules/<package>/` |
| Composer (PHP) | `composer show <package>` | `vendor/<package>/` |
| Go | `go list -m -f '{{.Version}} {{.Dir}}' <module>` | the `Dir` it prints |
| Swift Package Manager | `Package.resolved` | `.build/checkouts/<repo>/`, or Xcode's `SourcePackages/checkouts/<repo>/` |
| pub (Flutter) | `pubspec.lock` | the package's `rootUri` in `.dart_tool/package_config.json` |
| PyPI | `pip show <package>` | the `Location` it prints, under the module folder |
| NuGet | `PackageReference` in `*.csproj` | `~/.nuget/packages/<id in lowercase>/<version>/` |
| Maven and Gradle (Android, Java, Kotlin Multiplatform) | `build.gradle(.kts)`, `gradle/libs.versions.toml` or `pom.xml` | none; AAR and JAR files can't carry them, so use the repo |

## Read the repo at the release tag

1. Find the repo. The package's own metadata often links it (`repository` in
   `package.json`, `scm` in the POM, `project_urls` on PyPI). If it doesn't,
   take it from the quickstart or the SDK list in the Auth0 docs; see
   [`references/tooling-auth0-docs/index.md`](../tooling-auth0-docs/index.md).
2. Find the tag for the installed version. Tag names differ between SDKs
   (`4.3.1`, `v4.33.0`, `auth0-server-js-v1.17.0`), so list them and match the
   version at the end rather than guess:

   ```bash
   git ls-remote --tags --refs https://github.com/auth0/Auth0.Android.git | grep -E '[/v-]4\.3\.1$'
   ```

3. Read the files at that tag:

   ```text
   https://raw.githubusercontent.com/<owner>/<repo>/<tag>/AGENTS.md
   ```

   In a monorepo, pick the tag that names your package
   (`auth0-server-js-v1.17.0`, not `auth0-auth-js-v1.17.0`); the files sit in
   the package's folder, e.g. `packages/auth0-server-js/`.

Never read `main`: it can document APIs the installed version doesn't have.

## If it fails

If no tag matches the installed version, or the files can't be fetched, use
the SDK's quickstart in the Auth0 docs, then the copy bundled with this skill,
`references/framework-<name>/index.md`. List `references/` to find the name.
The bundled copy can be older than the installed SDK, so say in your report
that you used it.
