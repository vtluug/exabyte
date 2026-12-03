#!/usr/bin/env python3
"""Add the hidden pride easter egg prompt."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from add_question_common import add_question  # noqa: E402

PEOPLE = [
    {"name": "Alan Turing", "aliases": ["Turing"], "tier": 1, "desc": "Alan Turing was a British mathematician and computer science pioneer who was prosecuted for being gay.", "wiki": "Alan Turing"},
    {"name": "Tim Cook", "aliases": ["Timothy Cook"], "tier": 1, "desc": "Tim Cook is the CEO of Apple and the first openly gay CEO of a Fortune 500 company.", "wiki": "Tim Cook"},
    {"name": "Chris Hughes", "aliases": ["Chris Hughes Facebook"], "tier": 2, "desc": "Chris Hughes is a Facebook co-founder and LGBTQ+ rights advocate.", "wiki": "Chris Hughes"},
    {"name": "Peter Thiel", "aliases": [], "tier": 2, "desc": "Peter Thiel is a PayPal co-founder and venture capitalist who is openly gay.", "wiki": "Peter Thiel"},
    {"name": "Megan Smith", "aliases": [], "tier": 3, "desc": "Megan Smith is a former US chief technology officer and Google executive who is openly lesbian.", "wiki": "Megan Smith"},
    {"name": "Sophie Wilson", "aliases": [], "tier": 3, "desc": "Sophie Wilson is a British computer scientist who designed the ARM instruction set and is a lesbian.", "wiki": "Sophie Wilson"},
    {"name": "Edie Windsor", "aliases": ["Edith Windsor"], "tier": 3, "desc": "Edie Windsor was an IBM programmer and LGBTQ+ rights activist whose case struck down DOMA.", "wiki": "Edie Windsor"},
    {"name": "Kara Swisher", "aliases": [], "tier": 3, "desc": "Kara Swisher is a technology journalist and podcast host who is openly lesbian.", "wiki": "Kara Swisher"},
    {"name": "Peter Arvai", "aliases": [], "tier": 4, "desc": "Peter Arvai is a co-founder of Prezi and an openly gay technology executive."},
    {"name": "Mårten Mickos", "aliases": ["Marten Mickos"], "tier": 4, "desc": "Mårten Mickos is a technology executive and former MySQL CEO who is openly gay."},
    {"name": "Tim Gill", "aliases": [], "tier": 4, "desc": "Tim Gill is the founder of Quark and a major LGBTQ+ philanthropist."},
    {"name": "Arlan Hamilton", "aliases": [], "tier": 4, "desc": "Arlan Hamilton is the founder of Backstage Capital and an openly lesbian investor."},
    {"name": "Leanne Pittsford", "aliases": [], "tier": 5, "desc": "Leanne Pittsford is the founder of Lesbians Who Tech."},
    {"name": "Joel Simkhai", "aliases": [], "tier": 5, "desc": "Joel Simkhai is the founder of Grindr."},
    {"name": "Sue Gardner", "aliases": [], "tier": 5, "desc": "Sue Gardner is a former Wikimedia Foundation executive director and is openly lesbian."},
    {"name": "Tom Coates", "aliases": [], "tier": 6, "desc": "Tom Coates is a British technologist and blogger who is openly gay."},
    {"name": "Kate Kendall", "aliases": [], "tier": 6, "desc": "Kate Kendall is an Australian entrepreneur and founder of CloudPeeps who is openly lesbian."},
]

INVALID = [
    {"match": ["gay", "lesbian", "lgbt", "lgbtq", "pride", "rainbow", "homosexual", "queer", "grindr"], "message": "That is an identity, symbol, or app, not a person."},
]

if __name__ == "__main__":
    add_question(
        "pride",
        "Name a gay person in tech",
        "Gay person in tech",
        PEOPLE,
        INVALID,
        extra={"secret": True},
    )
