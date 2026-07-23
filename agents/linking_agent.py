from collections import OrderedDict


class LinkingAgent:
    def related_events(self, event: dict, all_events: list[dict], limit: int = 3) -> list[dict]:
        """Spoke links: every other event, same-group first."""
        others = [e for e in all_events if e["slug"] != event["slug"]]
        others.sort(key=lambda e: e["group"] != event["group"])  # same group sorts first
        return others[:limit]

    def group_for_listing(self, events: list[dict]) -> "OrderedDict[str, list[dict]]":
        """Groups events by taxonomy group, preserving first-seen order."""
        groups: "OrderedDict[str, list[dict]]" = OrderedDict()
        for event in events:
            groups.setdefault(event["group"], []).append(event)
        return groups
