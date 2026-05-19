from app.agents.domains.data_analysis.skills.data_query import SKILLS


def get_all_skills(enabled_skills: list[str] | None = None) -> list:
    """Get all data analysis skills, optionally filtered by enabled_skills IDs."""
    all_skills = list(SKILLS)
    if enabled_skills is None:
        return all_skills
    return [s for s in all_skills if s.name in enabled_skills]
