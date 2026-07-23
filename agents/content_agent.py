from dataclasses import dataclass

from config.settings import settings
from utils.file_manager import read_json
from utils.logger import get_logger
from utils.validator import Validator

log = get_logger("agents.content_agent")


@dataclass
class ContentBundle:
    events: list[dict]
    taxonomy: dict


class ContentAgent:
    def __init__(self):
        self.validator = Validator()

    def load(self) -> ContentBundle:
        events = read_json(settings.events_file)
        taxonomy = read_json(settings.taxonomy_file)

        clean_events = []
        for event in events:
            result = self.validator.validate_event(event)
            for warning in result.warnings:
                log.warning(warning)
            if not result.ok:
                for error in result.errors:
                    log.error(error)
                raise ValueError(f"Event '{event.get('slug')}' failed validation — see errors above")

            subtype_info = taxonomy["subtypes"].get(event["subtype"])
            if not subtype_info:
                raise ValueError(
                    f"Event '{event['slug']}' has subtype '{event['subtype']}' "
                    f"which is not defined in data/taxonomy.json"
                )
            event = {**event, "template": subtype_info["template"], "group": subtype_info["group"]}
            clean_events.append(event)

        log.info("Loaded %d events across %d subtypes", len(clean_events), len(taxonomy["subtypes"]))
        return ContentBundle(events=clean_events, taxonomy=taxonomy)
