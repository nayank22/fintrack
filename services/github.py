import httpx
import logging

logger = logging.getLogger(__name__)

async def analyze_github_profile(username_or_url: str) -> dict:
    # Basic logic to parse username
    username = username_or_url.strip()
    if username.startswith('http'):
        username = username.rstrip('/').split('/')[-1]

    api_url = f"https://api.github.com/users/{username}"
    repos_url = f"https://api.github.com/users/{username}/repos?per_page=100&sort=updated"

    headers = {
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "Developer-Intelligence-System"
    }

    try:
        async with httpx.AsyncClient() as client:
            user_resp = await client.get(api_url, headers=headers)
            if user_resp.status_code != 200:
                return {"error": f"Failed to fetch GitHub profile for {username}"}

            user_data = user_resp.json()

            repos_resp = await client.get(repos_url, headers=headers)
            repos_data = repos_resp.json() if repos_resp.status_code == 200 else []

            # Basic Analysis
            languages = {}
            total_stars = 0
            has_readme_count = 0

            for repo in repos_data:
                lang = repo.get("language")
                if lang:
                    languages[lang] = languages.get(lang, 0) + 1
                total_stars += repo.get("stargazers_count", 0)
                # Heuristic: description or large size indicates potential README
                if repo.get("description"):
                    has_readme_count += 1

            return {
                "username": user_data.get("login"),
                "public_repos": user_data.get("public_repos"),
                "followers": user_data.get("followers"),
                "total_stars": total_stars,
                "languages": languages,
                "repos_with_descriptions_heuristic": has_readme_count,
                "avatar_url": user_data.get("avatar_url")
            }

    except Exception as e:
        logger.error(f"Error scraping GitHub: {e}")
        return {"error": str(e)}
