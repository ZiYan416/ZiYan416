# Lunar Studio V9

Python 3.10+: `python -m pip install -r requirements.txt` then `python scripts/generate.py` regenerates both themes. `python scripts/validate.py` validates the 24 SVGs. Open `preview.html` for the original standalone theme transition. GitHub uses theme-aware pictures, not JavaScript. The public repository is unchanged.

## Social links

Email and CSDN use the public Lunalbl About-page links. LinkedIn and Google Scholar use the URLs supplied by the profile owner. Change `config/profile.json` and run `python scripts/generate.py` then `python scripts/build_preview.py` to rebuild SVGs, README and preview.

## Data

The initial statistics reproduce the user-provided Dec 7 screenshot (language percentages rounded at source; the bar is normalized). The calendar is not available and remains explicitly unsynced. `python scripts/generate.py --sync` uses REST for public non-fork repository language bytes and stars, GraphQL for visible lifetime calendar totals/streaks and annual commit contributions, total visible PR/issue counts, and distinct repositories with visible commits/issues/PRs/reviews in the last year. Counts may differ from third-party providers. Repository union is suppressed if any API list hits its 100-repository cap. Use `PROFILE_TOKEN` or `GITHUB_TOKEN` with appropriate permissions. Confirm any private contribution aggregates are safe to publish. Online API and GitHub rendering have not been tested. Failed sync preserves the prior snapshot.

The V7 moon and nebula are generated locally by `scripts/lunar_art.py` using deterministic terrain relief, directional lighting, and multiscale noise. PNG textures are embedded into SVGs, so no external image service or JavaScript is required for GitHub. Serif display typography uses system fallbacks; body text remains sans-serif. The GitHub mark is decorative, not a score/rank. Social icons are monochrome vector artwork. Contribution starfield is inspired by [Galaga](https://github.com/abozanona/pacman-contribution-graph).

## Deploy to ZiYan416/ZiYan416

1. Review the source on a separate branch, merge into the public profile repository's `main` branch. Do not commit the standalone preview or Python cache.
2. Run **Update Lunar profile** from Actions on `main`. The workflow first uses `PROFILE_TOKEN` if configured; otherwise it tries the repository's built-in `GITHUB_TOKEN`.
3. If GraphQL access fails, create a dedicated personal access token for public data (start with a classic token without scopes), then add it in Settings > Secrets and variables > Actions as `PROFILE_TOKEN`. Never commit the token. If GitHub rejects the public repository query, review the specific permission error rather than granting broad private-repository access.
4. Re-run the workflow. Confirm the generated calendar and metrics, and inspect the public profile in both themes. The schedule is 01:25 UTC (09:25 UTC+8), daily. The built-in `GITHUB_TOKEN` is used for the repository commit, independently of the optional data token.
5. Do not use a token with private repository or user scopes unless you have explicitly chosen to publish the resulting aggregate contribution counts. The published snapshot contains daily counts, not repository names.

V7 removes the R&D Engineer and interests lines. The original screenshot snapshot is retained until the first successful online sync; the contribution calendar remains explicitly unsynced.

## Personal signature (optional)

The banner uses plain `Suzi Jay` text until `config/signature.json` is supplied. Do not create a substitute signature. Extract the original Remotion SVG paths, stroke order, widths and timing. The generator fits them into a 535 × 95 design-pixel slot, preserves aspect ratio, applies the active theme foreground, and animates each path once with SMIL. If the original uses filled outlines, masks or brush textures, port that geometry and masks separately instead of treating the outline as a centerline stroke.

JSON format (schematic only; replace with the original path data):

```json
{
  "viewBox": [0, 0, 600, 120],
  "strokes": [
    {"d": "M0 20 L100 20", "stroke_width": 3, "start_ms": 0, "duration_ms": 800}
  ]
}
```

For a Remotion composition at `fps`, convert frame positions to milliseconds using `1000 * frame / fps`. Use the original viewBox and per-stroke timings. Run `python scripts/generate.py`, `python scripts/validate.py`, and `python scripts/build_preview.py` to regenerate both themes. The GitHub README uses SVG images, not a React/Remotion runtime.

## V9

HarmonyOS and Linux replace TypeScript and JavaScript in Tech Stack. Both use Simple Icons vector outlines. The local preview theme toggle overlays the banner; the published README contains no theme button.


### Statistics and signature

Commit count uses the original GitHub Readme Stats REST author search when available, falling back to GraphQL visible commit contributions. The rank ring uses the upstream GitHub Readme Stats heuristic (not an official GitHub rank); see THIRD_PARTY_LICENSES.md. The original Remotion signature SVG is embedded in the banner with its original viewBox, filled outlines, 1.75-second write-on and complete 30-second loop. Theme variables are scoped to the embedded SVG. The JSON export remains available for future editing. Linked cards use adaptive SVGs in assets/auto/ to avoid inconsistent picture fallback.

### Rendering performance

The hero and contribution nebula textures use lossless WebP when its decoded RGBA pixels exactly match the generated PNG source and the encoded payload is smaller; otherwise the encoder keeps PNG. The contribution starfield preserves the 100 original particles and their initial positions, radii and opacity, but quantizes drift periods to 5–14 seconds and shares translations across up to ten seamless tiled groups. No layout, palette, signature loop, satellite path, or statistic is changed. Tech Stack and Streak remain static; the rank ring retains its one-shot animation. Browser performance depends on device and renderer; grouping is not a guarantee of GPU compositing.
