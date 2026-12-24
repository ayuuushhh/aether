"""The rulebook: which kinds of record exist, and which links between them are allowed.

This is the only definition. Any change needs a new VERSION, so old records can still be read.
"""

VERSION = 1

LINKS = {
    ("reading", "part_of", "investigation"),
    ("estimate", "part_of", "investigation"),
    ("estimate", "uses", "reading"),
    ("estimate", "made_by", "model"),
}


def check_link(from_id: str, link: str, to_id: str) -> None:
    """Refuse a link the rulebook does not allow. IDs look like "reading:3"."""
    kinds = (from_id.split(":")[0], link, to_id.split(":")[0])
    if kinds not in LINKS:
        raise ValueError(f"The ontology does not allow {from_id} {link} {to_id}.")
