import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from config.settings import settings
from utils.file_manager import read_yaml


@dataclass
class ValidationResult:
    ok: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


class Validator:
    def __init__(self, rules_path: Path | None = None):
        self.rules = read_yaml(rules_path or settings.rules_file)

    def validate_event(self, event: dict[str, Any]) -> ValidationResult:
        errors: list[str] = []
        warnings: list[str] = []

        for field_name in self.rules["required_event_fields"]:
            if field_name not in event or event[field_name] in (None, "", []):
                if field_name == "year":
                    continue
                errors.append(f"'{event.get('slug', '?')}' is missing required field '{field_name}'")

        slug_regex = self.rules["file_naming"]["slug_regex"]
        if not re.match(slug_regex, event.get("slug", "")):
            errors.append(f"slug '{event.get('slug')}' does not match required pattern {slug_regex}")

        image = event.get("image", "")
        allowed_ext = tuple(self.rules["images"]["allowed_extensions"])
        if not image.lower().endswith(allowed_ext):
            errors.append(f"'{event.get('slug')}' image '{image}' has an unsupported extension")

        if self.rules["images"]["require_local_asset"]:
            local_path = settings.images_dir / image
            if not local_path.exists():
                warnings.append(
                    f"'{event.get('slug')}' has no local image at images/{image} — "
                    f"page will build but the photo will be missing until it's added"
                )

        return ValidationResult(ok=not errors, errors=errors, warnings=warnings)

    def validate_no_placeholders(self, rendered_html: str, source_name: str) -> ValidationResult:
        errors = []
        for forbidden in self.rules["code_completeness"]["forbidden_strings"]:
            if forbidden.lower() in rendered_html.lower():
                errors.append(f"{source_name} contains forbidden placeholder text: '{forbidden}'")
        return ValidationResult(ok=not errors, errors=errors)
