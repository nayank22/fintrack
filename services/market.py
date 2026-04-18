def generate_market_report(github_data: dict, audit_data: dict = None) -> dict:
    if "error" in github_data:
        return {"error": "Insufficient data to generate report"}

    repos = github_data.get("public_repos", 0)
    stars = github_data.get("total_stars", 0)

    # Heuristic Scoring (1-10)
    modularity_score = min(10, max(1, (repos * 0.5) + (stars * 0.1)))
    test_coverage_score = min(10, max(1, (github_data.get("repos_with_descriptions_heuristic", 0) * 0.8)))

    overall_score = (modularity_score + test_coverage_score) / 2

    # Level Calculation
    demonstrated_level = "Junior"
    if overall_score > 7:
        demonstrated_level = "Senior"
    elif overall_score > 4:
        demonstrated_level = "Mid-Level"

    feedback = [
        f"Your repository organization shows a score of {modularity_score:.1f}/10.",
        f"Test coverage and documentation presence scores {test_coverage_score:.1f}/10.",
    ]

    if overall_score < 5:
        feedback.append("Focus on adding comprehensive READMEs and basic unit tests to your public repositories. This moves you from Junior to Mid-level.")
    elif overall_score < 8:
        feedback.append("You have solid projects. To reach Senior level, focus on advanced architectural patterns and CI/CD pipelines.")

    roadmap = [
        {"week": "1-4", "goal": "Improve documentation and add basic tests to top 3 repositories."},
        {"week": "5-8", "goal": "Implement a CI/CD pipeline (e.g., GitHub Actions) for an active project."},
        {"week": "9-12", "goal": "Contribute to an open-source project or build a complex microservice architecture."}
    ]

    return {
        "overall_score": round(overall_score, 1),
        "modularity_score": round(modularity_score, 1),
        "test_coverage_score": round(test_coverage_score, 1),
        "demonstrated_level": demonstrated_level,
        "market_fit": "Companies looking for " + demonstrated_level + " developers.",
        "actionable_feedback": feedback,
        "roadmap": roadmap
    }

def generate_resume_points(github_data: dict) -> list:
    points = []
    repos = github_data.get("public_repos", 0)
    stars = github_data.get("total_stars", 0)
    langs = github_data.get("languages", {})

    top_lang = max(langs, key=langs.get) if langs else "various languages"

    points.append(f"Developed and maintained {repos} public repositories, primarily using {top_lang}.")
    if stars > 0:
        points.append(f"Authored open-source projects accumulating {stars} total stars, demonstrating community value.")

    points.append("Demonstrated consistent version control practices and code organization across multiple personal projects.")

    return points
