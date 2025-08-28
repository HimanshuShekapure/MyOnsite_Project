from typing import Any, Dict, List


Relation = Dict[str, Any]


def simple_relationships(text: str, entities: List[Dict[str, Any]]) -> List[Relation]:
    relations: List[Relation] = []
    # Example: link EMAIL with nearby PERSON tokens if both present (very naive)
    persons = [e for e in entities if e.get("label") in ("PERSON", "NAME")]
    emails = [e for e in entities if e.get("label") in ("EMAIL",)]
    for em in emails:
        # pick closest person by start distance
        closest = None
        best = 10**9
        for p in persons:
            d = abs((p.get("start", 0)) - (em.get("start", 0)))
            if d < best:
                best, closest = d, p
        if closest:
            relations.append({
                "type": "CONTACT_EMAIL",
                "source": closest,
                "target": em,
                "score": 0.5,
            })
    return relations


