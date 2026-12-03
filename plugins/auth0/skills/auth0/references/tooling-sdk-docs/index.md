# Auth0 SDK guidance

How to find and read an Auth0 SDK's own guidance for the version the project
uses. Read it before writing code against the SDK. It matches that version, so
it wins on code when it disagrees with the Auth0 docs.

If you don't know the feature yet, read its Auth0 docs page first
([`references/tooling-auth0-docs/index.md`](../tooling-auth0-docs/index.md)),
then come back here.

## 1. Find the SDK's files

**JavaScript or TypeScript SDK:** read `node_modules/<package>/`. The installed
version is in its `package.json`.

**Any other SDK:** read the installed package if your ecosystem keeps its
files on disk:

| Ecosystem | Installed version | Installed files |
|---|---|---|
| PyPI | `pip show <package>` | the `Location` it prints, under the module folder |
| Go | `go list -m -f '{{.Version}} {{.Dir}}' <module>` | the `Dir` it prints |
| Swift Package Manager | `Package.resolved` | `.build/checkouts/<repo>/`, or Xcode's `SourcePackages/checkouts/<repo>/` |
| Composer (PHP) | `composer show <package>` | `vendor/<package>/` |
| pub (Flutter) | `pubspec.lock` | the package's `rootUri` in `.dart_tool/package_config.json` |

Android, Java, Kotlin Multiplatform and .NET packages don't carry these files.
For those, and when the installed package lacks them, read the SDK's repo at
the release tag (section 3), unless "Skills not yet released" below lists
the SDK. Take the installed version from `build.gradle(.kts)`,
`gradle/libs.versions.toml` or `pom.xml`, or from the `PackageReference` in
`*.csproj`.

Nothing installed yet: use the latest release on the package registry and say
so. For Maven that is `<release>` in
`https://repo1.maven.org/maven2/<group as path>/<artifact>/maven-metadata.xml`
(e.g. `com/auth0/android/auth0`); for npm, `npm view <package> version`; for
PyPI, `info.version` in `https://pypi.org/pypi/<package>/json`. Don't take the
last line of `git ls-remote`: tags aren't listed in version order.

## 2. Read them in this order

1. **`skills/` and `docs/` (or `guides/`).** Start at `skills/SKILL.md`, then
   the sub-skill for the task, such as `skills/mfa/SKILL.md`. Run each skill's
   Verify section when you verify. `AGENTS.md` says where these live when the
   SDK uses other paths. Skip a `docs/` folder that is a generated API site
   (HTML, DocC or docfx output).
2. **If there are no skills or docs: `examples/`.** `EXAMPLES.md` indexes it;
   read the file for the task.
3. **`README.md`** for setup the others don't cover.
4. **For a major upgrade:** the migration guide, such as `V4_MIGRATION_GUIDE.md`.

A skill's `library_version` can be older than the installed version. The
installed version wins; say so. Read the SDK's source only for an API that the
skills, docs and examples don't cover.

## 3. Read the repo at the release tag

1. Find the repo. The package metadata usually links it (`repository` in
   `package.json`, `scm` in the POM, `project_urls` on PyPI). Otherwise take it
   from the SDK list in the Auth0 docs.
2. Find the tag. Tag names differ (`4.3.1`, `v4.33.0`,
   `auth0-server-js-v1.17.0`), so list them and match the version at the end:

   ```bash
   git ls-remote --tags --refs https://github.com/auth0/Auth0.Android.git | grep -E '[/v-]4\.3\.1$'
   ```

3. Read the files at that tag, in the order of section 2. Fetch them with
   `curl -sL`; a fetch tool that summarizes pages returns a paraphrase, not
   the file:

   ```text
   https://raw.githubusercontent.com/<owner>/<repo>/<tag>/skills/SKILL.md
   ```

   For an SDK listed under "Skills not yet released" below, read `skills/`
   at the commit given there. Otherwise a 404 on `skills/SKILL.md` means that
   release has no skills; go on to `EXAMPLES.md` and `README.md` at the same
   tag. In a monorepo, pick the tag that names your package; the files sit in
   the package's folder, such as `packages/auth0-server-js/`.

Never read `main`: it can document APIs the installed version doesn't have.

## Skills not yet released

These SDKs have skills under review that no release contains yet. Read their
`skills/` from the commit below instead of the tag; read everything else
(README, examples, the migration guide) at the installed tag as usual. Say in
your report that the skills are pre-release.

| SDK repo | Read `skills/` at | Remove the row when |
|---|---|---|
| `auth0/Auth0.Android` | `7b9a7bdfd16189bf62c8ed7cf092ee05c2a1a264` ([#1143](https://github.com/auth0/Auth0.Android/pull/1143)) | a release contains `skills/` |

Start with the hub, then the sub-skill it names:

```bash
curl -sL https://raw.githubusercontent.com/auth0/Auth0.Android/7b9a7bdfd16189bf62c8ed7cf092ee05c2a1a264/skills/SKILL.md
```

## If it fails

If no tag matches or nothing at the tag can be fetched, use the SDK's
quickstart in the Auth0 docs, then the copy bundled with this skill if there
is one, `references/framework-<name>/index.md` (list `references/` to find
it). The bundled copy can be older than the SDK, so say in your report that
you used it.
