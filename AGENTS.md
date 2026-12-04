# Repository Guidelines

## Service Architecture

MusicGardServer is a Python backend built around FastAPI and PostgreSQL. Its planned API supports browsing and searching a music catalog, streaming tracks, managing user accounts, and sharing public playlists. Store track metadata and source URLs in PostgreSQL. The audio stays on public music providers such as Music-Fa, Music-Del, and Ahangify; playback uses the provider’s audio URL.

Prioritize two features: scraping provider pages to discover tracks and audio URLs, and checking whether each provider is reachable. A reachable provider can still have a broken track link, so distinguish provider health from individual stream availability.

## Project Structure

The repository has no application or test directories yet. When adding a provider, keep its page parser separate from network requests and FastAPI routes. This lets contributors test markup changes using a saved page without contacting the provider or starting the API.

## Development Commands

There is no build, start, or test command yet. Use `git ls-files` to inspect the tracked project files. When introducing the server, document the runtime version, dependency installation command, local startup command, and a sample request in `README.md` so contributors can reproduce the setup from a fresh checkout.

## Coding Style and Naming

No formatter or linter is configured. For Python contributions, use four spaces per indentation level, `snake_case` for modules and functions, and descriptive names such as `parse_track_page`. Keep Farsi text examples in UTF-8.

## Testing Guidelines

No test framework or coverage threshold is configured. For a Python parser, place tests in `tests/test_<provider>.py` and small HTML samples in `tests/fixtures/`. Include a Farsi track title and a page with a missing audio link. Run parser tests against these local samples so results do not depend on a live provider. Document the test command when adding the first suite.

## Commits and Pull Requests

The history contains only `Initial commit`, so no commit prefix is established. Use a short, descriptive subject, such as `Add track parser for provider X`. In a pull request, identify the affected provider or endpoint, explain the behavior change, list the checks you ran, and link a related issue if one exists.
