import os
import random
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
import streamlit as st
import streamlit.components.v1 as components

# ============================================================
# CONSTANTS & BOARD DATA
# ============================================================

ASCENSION_HP = 150_000
VICTORY_SP = 7_000_000
MAX_STANDARD_UPGRADE = 5_000
ARCHITECT_MAX_UPGRADE = 7_500

ARCHETYPES = [
    "The Agronomist",
    "The Navigator",
    "The Griot",
    "The Architect",
    "The Alchemist",
    "The Liberator",
    "The Acoustic Engineer",
    "The Cosmologist",
]

SQUARE_LORE: Dict[Tuple[int, int], Dict[str, str]] = {
    (1, 7): {
        "title": "Simi Valley",
        "tag": "Historical",
        "text": (
            "Site of the 1992 state trial where four LAPD officers were acquitted "
            "in the beating of Rodney King—a verdict that sparked the 1992 Los Angeles uprising."
        ),
    },
    (1, 13): {
        "title": "Yanga",
        "tag": "Historical",
        "text": (
            "Named after Gaspar Yanga, who led a Maroon community in Veracruz, Mexico, "
            "that resisted Spanish rule and negotiated freedom in 1609."
        ),
    },
    (1, 19): {
        "title": "Angola",
        "tag": "Historical",
        "text": (
            "Louisiana State Penitentiary, built on the former Angola plantation where enslaved people "
            "from Angola were forced to labor. It remains the largest maximum-security prison in the US."
        ),
    },
    (1, 21): {
        "title": "Lower Manhattan",
        "tag": "Historical",
        "text": (
            "Home to the 17th- and 18th-century African Burial Ground and the Wall Street slave market, "
            "highlighting how early American finance was built on enslaved labor."
        ),
    },
    (2, 6): {
        "title": "Great Dismal Swamp",
        "tag": "Historical / Literary",
        "text": (
            "A vast wetland along the Virginia–North Carolina border that sheltered thousands of "
            "self-emancipated Maroons for generations, inspiring Harriet Beecher Stowe's novel 'Dred'."
        ),
    },
    (2, 7): {
        "title": "Djalia",
        "tag": "Literary",
        "text": (
            "In Marvel's 'Black Panther' mythos (expanded by Ta-Nehisi Coates), Djalia is the collective "
            "spiritual memory of Wakanda—a plane where ancestral stories and knowledge endure."
        ),
    },
    (2, 11): {
        "title": "Drexciya",
        "tag": "Mythic / Musical",
        "text": (
            "An underwater Afrofuturist civilization imagined by the Detroit electronic duo Drexciya, "
            "populated by the unborn children of enslaved women thrown overboard during the Middle Passage."
        ),
    },
    (2, 17): {
        "title": "Stankonia",
        "tag": "Cultural / Musical",
        "text": (
            "OutKast's iconic 2000 album and creative headquarters in Atlanta—a symbol of Southern "
            "Black futurism, sonic experimentation, and uninhibited self-expression."
        ),
    },
    (2, 23): {
        "title": "Robledo",
        "tag": "Literary",
        "text": (
            "The fictional walled California town in Octavia E. Butler's 'Parable of the Sower' (1993), "
            "where protagonist Lauren Olamina begins the journey that births Earthseed."
        ),
    },
    (2, 24): {
        "title": "Maori Auckland",
        "tag": "Cultural / Historical",
        "text": (
            "Tāmaki Makaurau (Auckland), shaped by centuries of Māori stewardship, voyaging traditions, "
            "and ongoing Indigenous sovereignty across Aotearoa (New Zealand)."
        ),
    },
}


# ============================================================
# GAME ENGINE CLASSES
# ============================================================

@dataclass
class Square:
    num: int
    name: str
    sq_type: str
    base_value: int = 0
    upgrade_bonus: int = 0

    @property
    def current_value(self) -> int:
        return self.base_value + self.upgrade_bonus


def build_level_1_board() -> Dict[int, Square]:
    return {
        1: Square(1, "Become", "Corner", 100),
        2: Square(2, "Orlando", "Standard", 800),
        3: Square(3, "Houston", "Standard", 1200),
        4: Square(4, "BioAgriculture", "Mid-Row", 1500),
        5: Square(5, "Los Angeles", "Standard", -500),
        6: Square(6, "San Francisco", "Standard", 1500),
        7: Square(7, "Simi Valley", "Corner", 0),
        8: Square(8, "MSP", "Standard", 1000),
        9: Square(9, "Detroit", "Standard", -700),
        10: Square(10, "Charter Planes", "Mid-Row", 250),
        11: Square(11, "Saint Louis", "Standard", 1800),
        12: Square(12, "Chicago", "Standard", 2200),
        13: Square(13, "Yanga", "Corner", 0),
        14: Square(14, "Atlanta", "Standard", 2500),
        15: Square(15, "New Orleans", "Standard", -1000),
        16: Square(16, "BioAgriculture", "Mid-Row", 1500),
        17: Square(17, "Memphis", "Standard", 2000),
        18: Square(18, "Pittsburgh", "Standard", -900),
        19: Square(19, "Angola", "Corner", -400),
        20: Square(20, "Richmond", "Standard", 1600),
        21: Square(21, "Lower Manhattan", "Standard", -1500),
        22: Square(22, "Charter Planes", "Mid-Row", 250),
        23: Square(23, "Philadelphia", "Standard", 2800),
        24: Square(24, "Charleston", "Standard", 2400),
    }


def build_level_2_board() -> Dict[int, Square]:
    return {
        1: Square(1, "Wakanda", "Corner", 15_000),
        2: Square(2, "Liverpool", "Standard", 16_000),
        3: Square(3, "Costa Verde", "Standard", 22_000),
        4: Square(4, "Energy Lotion", "Mid-Row", 40_000),
        5: Square(5, "Black Brain Belt", "Standard", 34_000),
        6: Square(6, "Great Dismal Swamp", "Standard", 18_000),
        7: Square(7, "Djalia", "Corner", 0),
        8: Square(8, "Montreal", "Standard", 24_000),
        9: Square(9, "Havana", "Standard", 30_000),
        10: Square(10, "Teleporter", "Mid-Row", 0),
        11: Square(11, "Drexciya", "Standard", 36_000),
        12: Square(12, "Lagos", "Standard", 28_000),
        13: Square(13, "Peace", "Corner", 8_000),
        14: Square(14, "Beyond", "Standard", 40_000),
        15: Square(15, "Milky Way", "Standard", 44_000),
        16: Square(16, "Energy Lotion", "Mid-Row", 40_000),
        17: Square(17, "Stankonia", "Standard", 50_000),
        18: Square(18, "Infinitum", "Standard", 32_000),
        19: Square(19, "Haiti", "Corner", 2_500),
        20: Square(20, "Suriname", "Standard", 28_000),
        21: Square(21, "Kingston", "Standard", 38_000),
        22: Square(22, "Teleporter", "Mid-Row", 0),
        23: Square(23, "Robledo", "Standard", 20_000),
        24: Square(24, "Maori Auckland", "Standard", 60_000),
    }


@dataclass
class Card:
    name: str
    deck: str
    scope: str
    duration: int = 0
    hp_delta: int = 0
    sp_delta: int = 0
    upgrade_ratio_bonus: float = 0.0
    soul_sacrifice_discount: float = 0.0
    description: str = ""

    def copy(self) -> "Card":
        return Card(**self.__dict__)


def build_deck(templates: List[Card], target_size: int = 60) -> List[Card]:
    deck: List[Card] = []
    while len(deck) < target_size:
        for t in templates:
            if len(deck) < target_size:
                deck.append(t.copy())
    random.shuffle(deck)
    return deck


def build_all_decks() -> Dict[str, List[Card]]:
    fortune_templates = [
        Card("Mutual Aid Grant", "Fortune", "immediate", hp_delta=2_500, description="Gain +2,500 HP."),
        Card("Community Harvest", "Fortune", "global", duration=2, hp_delta=800, description="All L1 players +800 HP/rnd for 2 rnds."),
        Card("Transit Delay", "Fortune", "immediate", hp_delta=-600, description="Lose 600 HP."),
        Card("Civic Stimulus", "Fortune", "immediate", hp_delta=4_000, description="Gain +4,000 HP."),
        Card("Grid Outage", "Fortune", "global", duration=2, hp_delta=-300, description="All L1 players -300 HP/rnd for 2 rnds."),
        Card("Safe Haven", "Fortune", "personal", duration=2, hp_delta=1_000, description="Gain +1,000 HP/rnd for 2 rnds."),
    ]
    insight_templates = [
        Card("Structural Blueprint", "Insight", "personal", duration=3, upgrade_ratio_bonus=0.5, description="+0.5 to HP upgrade ratio for 3 rnds."),
        Card("Grounded Focus", "Insight", "personal", duration=3, hp_delta=600, description="Gain +600 HP/rnd for 3 rnds."),
        Card("Cross-Row Synergy", "Insight", "global", duration=2, hp_delta=500, description="All L1 players +500 HP/rnd for 2 rnds."),
        Card("Resilience Study", "Insight", "immediate", hp_delta=3_000, description="Gain +3,000 HP."),
        Card("Corner Immunity", "Insight", "personal", duration=2, hp_delta=750, description="Gain +750 HP/rnd for 2 rnds."),
        Card("Collective Foresight", "Insight", "global", duration=3, hp_delta=400, description="All L1 players +400 HP/rnd for 3 rnds."),
    ]
    basie_templates = [
        Card("Swing Cadence", "Basie", "global", duration=3, sp_delta=4_000 * 3, description="+12,000 SP/rnd to all L2 for 3 rnds."),
        Card("Midnight Pulse", "Basie", "personal", duration=2, sp_delta=6_000 * 3, description="+18,000 SP/rnd for 2 rnds."),
        Card("Ensemble Groove", "Basie", "global", duration=4, sp_delta=3_000 * 3, description="+9,000 SP/rnd to all L2 for 4 rnds."),
        Card("Blue Note Surge", "Basie", "immediate", sp_delta=10_000 * 3, description="Gain +30,000 SP."),
        Card("Call & Response", "Basie", "global", duration=2, sp_delta=5_000 * 3, description="+15,000 SP/rnd to all L2 for 2 rnds."),
        Card("Harmonic Drift", "Basie", "personal", duration=3, sp_delta=4_500 * 3, description="+13,500 SP/rnd for 3 rnds."),
    ]
    paragon_templates = [
        Card("Ancestral Chorus", "Paragon", "global", duration=3, sp_delta=8_000 * 3, description="+24,000 SP/rnd to all L2 for 3 rnds."),
        Card("Beacon of Grace", "Paragon", "personal", duration=3, soul_sacrifice_discount=0.25, description="25% off Soul Sacrifice cost for 3 rnds."),
        Card("Cosmic Resonance", "Paragon", "immediate", sp_delta=25_000 * 3, description="Gain +75,000 SP."),
        Card("Sovereign Light", "Paragon", "global", duration=2, sp_delta=10_000 * 3, description="+30,000 SP/rnd to all L2 for 2 rnds."),
        Card("Landmark Amplifier", "Paragon", "personal", duration=3, sp_delta=7_500 * 3, description="+22,500 SP/rnd for 3 rnds."),
        Card("Generational Tide", "Paragon", "immediate", sp_delta=35_000 * 3, description="Gain +105,000 SP."),
    ]
    return {
        "Fortune": build_deck(fortune_templates, 60),
        "Insight": build_deck(insight_templates, 60),
        "Basie": build_deck(basie_templates, 60),
        "Paragon": build_deck(paragon_templates, 60),
    }


@dataclass
class Player:
    name: str
    archetype: str
    hp: int = 1_500
    sp: int = 0
    level: int = 1
    pos: int = 1
    simi_valley_turns: int = 0
    yanga_turns: int = 0
    djalia_turns: int = 0
    peace_turns: int = 0
    haiti_pass_tokens: int = 0
    active_cards: List[Card] = field(default_factory=list)

    def gain_sp(self, amount: int) -> int:
        gained = amount * (2 if self.djalia_turns > 0 else 1)
        self.sp += gained
        return gained

    def active_upgrade_ratio_bonus(self) -> float:
        return sum(c.upgrade_ratio_bonus for c in self.active_cards)

    def active_soul_sacrifice_discount(self) -> float:
        return min(0.75, sum(c.soul_sacrifice_discount for c in self.active_cards))


class SojournersTrailGame:
    def __init__(self, num_players: int = 8):
        self.l1_board = build_level_1_board()
        self.l2_board = build_level_2_board()
        self.decks: Dict[str, List[Card]] = build_all_decks()
        self.discards: Dict[str, List[Card]] = {k: [] for k in self.decks}
        self.global_cards: List[Card] = []
        self.round_num = 0
        self.players: List[Player] = [
            Player(f"Player {i + 1}", ARCHETYPES[i]) for i in range(num_players)
        ]

    def discard(self, card: Card):
        self.discards[card.deck].append(card)

    @property
    def collective_sp(self) -> int:
        return sum(p.sp for p in self.players)

    @property
    def all_ascended(self) -> bool:
        return all(p.level == 2 for p in self.players)

    def board_distance(self, a: int, b: int) -> int:
        diff = abs(a - b)
        return min(diff, 24 - diff)

    def award_griot_resonance(self, griot: Player):
        if griot.archetype == "The Griot" and griot.level == 2:
            for ally in self.players:
                if ally is not griot and ally.level == 2 and self.board_distance(griot.pos, ally.pos) <= 3:
                    ally.sp += 5_000

    def check_ascension(self, player: Player):
        if player.level == 1 and player.hp >= ASCENSION_HP:
            player.level = 2
            player.pos = 1
            player.simi_valley_turns = 0
            player.yanga_turns = 0
            player.sp = 15_000

    def draw_card(self, p: Player, deck_name: str):
        if not self.decks[deck_name]:
            self.decks[deck_name] = self.discards[deck_name]
            self.discards[deck_name] = []
            random.shuffle(self.decks[deck_name])
        if not self.decks[deck_name]:
            return
        card = self.decks[deck_name].pop()
        if card.scope == "immediate":
            if card.hp_delta:
                p.hp += card.hp_delta
            if card.sp_delta:
                p.gain_sp(card.sp_delta)
                self.award_griot_resonance(p)
            self.discard(card)
        elif card.scope == "personal":
            if len(p.active_cards) >= 2:
                self.discard(p.active_cards.pop(0))
            p.active_cards.append(card)
        elif card.scope == "global":
            self.global_cards.append(card)

        if p.archetype == "The Alchemist" and deck_name in ("Basie", "Paragon"):
            for ally in self.players:
                if ally.level == 2:
                    ally.sp += 6_000

    def resolve_active_cards(self, p: Player):
        remaining = []
        for card in p.active_cards:
            if card.hp_delta and p.level == 1:
                p.hp += card.hp_delta
            if card.sp_delta and p.level == 2:
                p.gain_sp(card.sp_delta)
            card.duration -= 1
            if card.duration > 0:
                remaining.append(card)
            else:
                self.discard(card)
        p.active_cards = remaining

    def resolve_global_cards_end_of_round(self):
        remaining = []
        amp = 1.5 if any(p.archetype == "The Acoustic Engineer" and p.level == 2 for p in self.players) else 1.0
        for card in self.global_cards:
            for p in self.players:
                if card.hp_delta and p.level == 1:
                    p.hp += card.hp_delta
                if card.sp_delta and p.level == 2:
                    p.gain_sp(int(card.sp_delta * amp))
            card.duration -= 1
            if card.duration > 0:
                remaining.append(card)
            else:
                self.discard(card)
        self.global_cards = remaining

    def maybe_soul_sacrifice(self, donor: Player):
        if donor.level != 2:
            return
        l1_players = [p for p in self.players if p.level == 1]
        if not l1_players:
            return
        target = min(l1_players, key=lambda p: p.hp)
        base_cost = 18_750 if donor.archetype == "The Liberator" else 25_000
        cost = int(base_cost * (1.0 - donor.active_soul_sacrifice_discount()))
        hp_gift = 7_500 if donor.archetype == "The Liberator" else 5_000
        if donor.sp >= cost and target.hp < 10_000:
            donor.sp -= cost
            target.hp += hp_gift
            self.check_ascension(target)

    def phase_1_upkeep(self, p: Player):
        self.resolve_active_cards(p)
        if p.level == 1:
            if p.simi_valley_turns > 0:
                p.hp += 200 if p.archetype == "The Liberator" else -25
                p.simi_valley_turns -= 1
            if p.yanga_turns > 0:
                p.hp += 200
                p.yanga_turns -= 1
        else:
            if p.peace_turns > 0:
                p.gain_sp(8_000)
                p.peace_turns -= 1
            self.maybe_soul_sacrifice(p)

    def passed_square(self, old_pos: int, roll: int, target: int) -> bool:
        steps = (target - old_pos) % 24
        return 0 < steps <= roll

    def move_player(self, p: Player) -> int:
        if p.level == 1:
            roll = random.randint(1, 6)
            if roll == 6:
                if p.archetype == "The Acoustic Engineer":
                    p.hp += 2_000
                self.draw_card(p, random.choice(["Fortune", "Insight"]))
        else:
            d1, d2 = random.randint(1, 6), random.randint(1, 6)
            roll = d1 + d2
            if p.archetype == "The Navigator":
                candidates = [roll, roll - 1, roll + 1] if roll > 1 else [roll, roll + 1]
                for c in candidates:
                    if ((p.pos - 1 + c) % 24) + 1 in (4, 10, 16, 22, 24):
                        roll = c
                        break
            if d1 == d2:
                self.draw_card(p, random.choice(["Basie", "Paragon"]))

        old_pos = p.pos
        new_pos = ((old_pos - 1 + roll) % 24) + 1
        passed_wrap = (old_pos + roll) > 24

        if p.level == 2 and p.archetype == "The Cosmologist":
            if self.passed_square(old_pos, roll - 1, 10):
                new_pos = 10
            elif self.passed_square(old_pos, roll - 1, 22):
                new_pos = 22

        p.pos = new_pos

        if p.level == 1:
            if passed_wrap:
                p.hp += 100
                if p.archetype == "The Griot":
                    self.draw_card(p, "Insight")
            if p.archetype == "The Cosmologist":
                corners = sum(1 for c in (1, 7, 13, 19) if self.passed_square(old_pos, roll, c))
                if corners:
                    p.hp += 200 * corners
        else:
            if self.all_ascended:
                for corner in (1, 7, 13, 19):
                    if self.passed_square(old_pos, roll, corner):
                        for ally in self.players:
                            ally.sp += 2_500
            if passed_wrap:
                p.gain_sp(5_000)
            if p.haiti_pass_tokens > 0 and self.passed_square(old_pos, roll, 19):
                p.gain_sp(2_500)
                p.haiti_pass_tokens -= 1
        return roll

    def resolve_square(self, p: Player):
        landed_pos = p.pos
        if p.level == 1:
            sq = self.l1_board[landed_pos]
            if sq.name == "Simi Valley":
                p.simi_valley_turns = 3
            elif sq.name == "Yanga":
                p.yanga_turns = 3 if p.archetype == "The Griot" else 2
            elif sq.name == "Angola":
                if p.archetype == "The Liberator":
                    p.hp -= 200
                else:
                    p.hp -= 400
                    p.pos = 7
            elif sq.name == "BioAgriculture":
                p.hp += 3_000 if p.archetype == "The Agronomist" else 1_500
            elif sq.name == "Charter Planes":
                p.hp += 1_500 if p.archetype == "The Navigator" else 250
                p.pos = 22 if landed_pos == 10 else 10
            else:
                val = sq.current_value
                if val < 0 and p.archetype == "The Alchemist" and p.hp > 600:
                    p.hp = p.hp - 500 + int(abs(val) * 0.5)
                else:
                    p.hp += val
                if p.archetype == "The Cosmologist" and sq.name in ("Houston", "San Francisco"):
                    p.hp += 1_000
            if sq.sq_type in ("Corner", "Mid-Row"):
                self.draw_card(p, random.choice(["Fortune", "Insight"]))
        else:
            sq = self.l2_board[landed_pos]
            scored = False
            if sq.name == "Djalia":
                p.djalia_turns = 4 if p.archetype == "The Griot" else 3
            elif sq.name == "Peace":
                p.gain_sp(8_000)
                p.peace_turns = 2
                scored = True
            elif sq.name == "Haiti":
                p.gain_sp(2_500)
                p.haiti_pass_tokens = 2
                scored = True
            elif sq.name == "Energy Lotion":
                p.gain_sp(40_000)
                scored = True
                for ally in self.players:
                    if ally is not p and ally.level == 2:
                        ally.sp += 10_000
                for ally in self.players:
                    if ally.level == 2 and ally.archetype == "The Agronomist":
                        ally.sp += 12_000
                        self.draw_card(ally, "Basie")
            elif sq.name == "Teleporter":
                p.pos = 24
                p.gain_sp(self.l2_board[24].current_value)
                scored = True
            else:
                p.gain_sp(sq.current_value)
                scored = True

            if p.archetype == "The Architect" and landed_pos % 2 == 0:
                p.sp += 10_000
                for ally in self.players:
                    if ally is not p and ally.level == 2:
                        ally.sp += 3_000
            if scored:
                self.award_griot_resonance(p)
            if sq.sq_type in ("Corner", "Mid-Row"):
                self.draw_card(p, random.choice(["Basie", "Paragon"]))
            if p.djalia_turns > 0 and sq.name != "Djalia":
                p.djalia_turns -= 1

    def maybe_upgrade_square(self, p: Player):
        if p.level != 1:
            return
        sq = self.l1_board[p.pos]
        if sq.sq_type != "Standard":
            return
        cap = ARCHITECT_MAX_UPGRADE if p.archetype == "The Architect" else MAX_STANDARD_UPGRADE
        remaining_cap = cap - sq.upgrade_bonus
        if remaining_cap <= 0 or p.hp <= 1_500:
            return
        ratio = (1.5 if p.archetype == "The Architect" else 1.0) + p.active_upgrade_ratio_bonus()
        invest = min(p.hp - 1_500, 1_000, int(remaining_cap / ratio))
        if invest > 0:
            p.hp -= invest
            sq.upgrade_bonus = min(cap, sq.upgrade_bonus + int(invest * ratio))

    def end_of_round_solidarity(self):
        for level, bonus_type in ((1, "hp"), (2, "sp")):
            by_pos: Dict[int, List[Player]] = {}
            for p in self.players:
                if p.level == level:
                    by_pos.setdefault(p.pos, []).append(p)
            for group in by_pos.values():
                if len(group) >= 3:
                    for p in group:
                        if bonus_type == "hp":
                            p.hp += 500
                        else:
                            p.sp += 2_000

    def play_round(self) -> Optional[str]:
        self.round_num += 1
        for p in self.players:
            self.phase_1_upkeep(p)
            self.move_player(p)
            self.resolve_square(p)
            self.maybe_upgrade_square(p)
            self.check_ascension(p)
        self.end_of_round_solidarity()
        self.resolve_global_cards_end_of_round()
        for p in self.players:
            if p.level == 1 and p.hp <= 0:
                return "DEFEAT"
        if self.all_ascended and self.collective_sp >= VICTORY_SP:
            return "VICTORY"
        return None

    def run(self, max_rounds: int = 500) -> str:
        for _ in range(max_rounds):
            res = self.play_round()
            if res:
                return res
        return "TIMEOUT"


# ============================================================
# VISUAL BOARD RENDERER (DEFINED BEFORE UI CALLS)
# ============================================================

def render_visual_board(game: SojournersTrailGame, active_idx: int = 0):
    perimeter = [
        (1, 0, 0), (2, 1, 0), (3, 2, 0), (4, 3, 0), (5, 4, 0), (6, 5, 0), (7, 6, 0),
        (8, 6, 1), (9, 6, 2), (10, 6, 3), (11, 6, 4), (12, 6, 5), (13, 6, 6),
        (14, 5, 6), (15, 4, 6), (16, 3, 6), (17, 2, 6), (18, 1, 6), (19, 0, 6),
        (20, 0, 5), (21, 0, 4), (22, 0, 3), (23, 0, 2), (24, 0, 1),
    ]

    def build_grid(board: Dict[int, Square], level: int, border_col: str, token_col: str, title: str, current_idx: int) -> str:
        cells = []
        for num, gx, gy in perimeter:
            sq = board[num]
            tokens_html = []
            for idx, p in enumerate(game.players):
                if p.level == level and p.pos == num:
                    label = p.archetype.replace("The ", "")[:2].upper()
                    if idx == current_idx:
                        style = (
                            "display:inline-block;background:#ffffff;color:#0a101e;"
                            "font-size:10px;font-weight:bold;padding:2px 4px;"
                            "border-radius:50%;margin:1px;border:2px solid #ffd700;"
                            "box-shadow:0 0 8px #ffd700, 0 0 14px #ffd700;"
                            "animation:pulse 1s infinite;"
                        )
                    else:
                        style = (
                            f"display:inline-block;background:{token_col};color:#0a101e;"
                            "font-size:9px;font-weight:bold;padding:1px 3px;"
                            "border-radius:50%;margin:1px;opacity:0.85;"
                        )
                    tokens_html.append(f"<span title='{p.archetype}' style='{style}'>{label}</span>")

            bg = (
                "#2b1d14" if (sq.sq_type == "Corner" and level == 1)
                else "#12303c" if (sq.sq_type == "Corner" and level == 2)
                else "#142c1d" if sq.sq_type == "Mid-Row"
                else "#16223a"
            )
            cells.append(
                f"<div title='{sq.name}: {sq.current_value:+,}' "
                f"style='grid-column:{gx + 1};grid-row:{gy + 1};background:{bg};"
                f"border:1px solid {border_col};border-radius:4px;padding:3px;"
                f"display:flex;flex-direction:column;justify-content:space-between;min-height:56px;'>"
                f"<div style='font-size:9px;color:#d4af37;font-weight:bold;'>{num} {sq.name[:8]}</div>"
                f"<div style='font-size:9px;color:#aaa;'>{sq.current_value:+,}</div>"
                f"<div>{''.join(tokens_html)}</div></div>"
            )
        return (
            f"<div style='flex:1;min-width:340px;'>"
            f"<div style='color:{border_col};font-weight:bold;margin-bottom:6px;font-size:13px;'>{title}</div>"
            f"<div style='display:grid;grid-template-columns:repeat(7,1fr);gap:3px;"
            f"background:#0a101e;padding:8px;border:2px solid {border_col};border-radius:10px;'>"
            f"{''.join(cells)}"
            f"<div style='grid-column:2/7;grid-row:2/7;display:flex;align-items:center;justify-content:center;"
            f"color:{border_col};font-size:12px;font-weight:bold;opacity:0.7;text-align:center;'>"
            f"{title}</div></div></div>"
        )

    pulse_css = """
    <style>
      @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.22); }
        100% { transform: scale(1); }
      }
    </style>
    """
    html = (
        pulse_css
        + "<div style='display:flex;gap:16px;flex-wrap:wrap;font-family:Arial,sans-serif;'>"
        + build_grid(game.l1_board, 1, "#e68c14", "#f5b041", "LEVEL 1: PHYSICAL PLANE (HP)", active_idx)
        + build_grid(game.l2_board, 2, "#00d2ff", "#5dade2", "LEVEL 2: SPIRITUAL PLANE (SP)", active_idx)
        + "</div>"
    )
    components.html(html, height=490, scrolling=True)


# ============================================================
# STREAMLIT UI & SESSION STATE
# ============================================================

st.set_page_config(page_title="Sojourners' Trail", page_icon="🧭", layout="wide")

if "game" not in st.session_state:
    st.session_state.game = SojournersTrailGame(num_players=8)
    st.session_state.turn_idx = 0
    st.session_state.status = "Ready! Click **Roll Turn** to begin."
    st.session_state.outcome = None
    st.session_state.active_lore = None
    st.session_state.show_lore = True
    st.session_state.sim_results = None

game: SojournersTrailGame = st.session_state.game


@st.dialog("Historical & Literary Context", width="medium")
def show_lore_modal(lore: dict):
    st.caption(f"TAG: **{lore['tag']}**")
    st.subheader(lore["title"])
    st.write(lore["text"])
    if os.path.exists("sojourners_trail_poster.jpg"):
        st.image("sojourners_trail_poster.jpg", use_container_width=True)
    if st.button("Continue Turn", type="primary", use_container_width=True):
        st.session_state.active_lore = None
        st.rerun()


def execute_turn():
    if st.session_state.outcome:
        return
    p = game.players[st.session_state.turn_idx]
    game.phase_1_upkeep(p)
    roll = game.move_player(p)
    landed_pos = p.pos
    game.resolve_square(p)
    game.maybe_upgrade_square(p)
    game.check_ascension(p)

    if st.session_state.show_lore and (p.level, landed_pos) in SQUARE_LORE:
        st.session_state.active_lore = SQUARE_LORE[(p.level, landed_pos)]

    board = game.l1_board if p.level == 1 else game.l2_board
    st.session_state.status = (
        f"**{p.name} ({p.archetype})** rolled **{roll}** → "
        f"Level {p.level} • **{board[p.pos].name}** (Sq {p.pos})"
    )

    st.session_state.turn_idx = (st.session_state.turn_idx + 1) % len(game.players)
    if st.session_state.turn_idx == 0:
        game.round_num += 1
        game.end_of_round_solidarity()
        game.resolve_global_cards_end_of_round()
        for cp in game.players:
            if cp.level == 1 and cp.hp <= 0:
                st.session_state.outcome = "DEFEAT"
                st.session_state.status = f"DEFEAT in Round {game.round_num}: {cp.name} reached {cp.hp:,} HP."
                return
        if game.all_ascended and game.collective_sp >= VICTORY_SP:
            st.session_state.outcome = "VICTORY"
            st.session_state.status = f"VICTORY in Round {game.round_num}! Collective SP: {game.collective_sp:,}"


def run_20_game_sim():
    outcomes = {"VICTORY": 0, "DEFEAT": 0, "TIMEOUT": 0}
    win_rounds, rows = [], []
    for i in range(1, 21):
        g = SojournersTrailGame(num_players=8)
        res = g.run(max_rounds=500)
        outcomes[res] += 1
        if res == "VICTORY":
            win_rounds.append(g.round_num)
        rows.append({"Game": i, "Outcome": res, "Rounds": g.round_num, "Collective SP": f"{g.collective_sp:,}"})
    st.session_state.sim_results = {
        "outcomes": outcomes,
        "avg_win": f"{sum(win_rounds) / len(win_rounds):.1f}" if win_rounds else "N/A",
        "rows": rows,
    }


# ============================================================
# SIDEBAR & MAIN DASHBOARD
# ============================================================

with st.sidebar:
    st.title("Sojourners' Trail")
    st.caption("Two-Tier Cooperative Engine (HP → SP)")
    st.divider()
    st.session_state.show_lore = st.toggle("Show Lore Pop-ups", value=st.session_state.show_lore)
    if st.button("Roll Turn", type="primary", use_container_width=True, disabled=bool(st.session_state.outcome)):
        execute_turn()
        st.rerun()
    if st.button("Run 20-Game Simulation", use_container_width=True):
        run_20_game_sim()
    if st.button("Reset Game", use_container_width=True):
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        st.rerun()
    if os.path.exists("sojourners_trail_poster.jpg"):
        st.divider()
        st.image("sojourners_trail_poster.jpg", use_container_width=True)

st.markdown(f"### {st.session_state.status}")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Round", game.round_num)
m2.metric("Ascended", f"{sum(1 for p in game.players if p.level == 2)} / 8")
m3.metric("Collective SP", f"{game.collective_sp:,}")
m4.metric("SP Progress", f"{min(100, int((game.collective_sp / VICTORY_SP) * 100))}%")
st.progress(min(1.0, game.collective_sp / VICTORY_SP))

if st.session_state.active_lore:
    show_lore_modal(st.session_state.active_lore)

if st.session_state.outcome == "VICTORY":
    st.success("COLLECTIVE RESONANCE ACHIEVED — VICTORY!")
    if os.path.exists("architect_victory.jpg"):
        st.image("architect_victory.jpg", width=480)
elif st.session_state.outcome == "DEFEAT":
    st.error("THE GRIOT'S LAMENT — COLLECTIVE DEFEAT")
    if os.path.exists("griot_lament.jpg"):
        st.image("griot_lament.jpg", width=480)

tab_boards, tab_players, tab_sim = st.tabs(["Visual Boards", "8 Archetypes", "20-Game Simulator"])

with tab_boards:
    render_visual_board(game, st.session_state.get("turn_idx", 0))

with tab_players:
    cols = st.columns(4)
    for i, p in enumerate(game.players):
        with cols[i % 4]:
            with st.container(border=True):
                marker = "▶ " if (i == st.session_state.turn_idx and not st.session_state.outcome) else ""
                st.markdown(f"**{marker}{p.name}: {p.archetype}**")
                board = game.l1_board if p.level == 1 else game.l2_board
                st.caption(f"Level {p.level} • Sq {p.pos}: {board[p.pos].name}")
                st.write(f"**HP:** {p.hp:,} / {ASCENSION_HP:,}")
                st.write(f"**SP:** {p.sp:,}")
                if p.active_cards:
                    st.caption("Active: " + ", ".join(c.name for c in p.active_cards))

with tab_sim:
    if st.session_state.sim_results:
        res = st.session_state.sim_results
        s1, s2, s3, s4 = st.columns(4)
        s1.metric("Victories", res["outcomes"]["VICTORY"])
        s2.metric("Defeats", res["outcomes"]["DEFEAT"])
        s3.metric("Timeouts", res["outcomes"]["TIMEOUT"])
        s4.metric("Avg Win Round", res["avg_win"])
        st.dataframe(res["rows"], hide_index=True, use_container_width=True)
    else:
        st.info("Click **Run 20-Game Simulation** in the sidebar to test balance across 20 runs.")
