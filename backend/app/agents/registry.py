import importlib
import pkgutil
from app.agents import domains


class AgentRegistry:
    """Auto-discover and register agent templates from domains/ directory."""

    def __init__(self):
        self._templates = {}

    def register_all(self):
        """Scan domains/ directory and register all agent templates."""
        package = domains
        for importer, modname, ispkg in pkgutil.iter_modules(package.__path__):
            if ispkg:
                try:
                    config_mod = importlib.import_module(f"app.agents.domains.{modname}.config")
                    if hasattr(config_mod, "TEMPLATE_CONFIG"):
                        self._templates[modname] = config_mod.TEMPLATE_CONFIG
                except ImportError:
                    pass

    def get_template_configs(self) -> dict:
        return self._templates

    def seed_to_db(self, db):
        """Seed template configs to database."""
        from app.models.agent_template import AgentTemplate
        from app.services.agent_template_service import seed_templates

        seed_templates(db)
