from ex3 import CreatureFactory, FlameFactory, TransformCreatureFactory
from ex4 import (
    AggressiveStrategy,
    BattleStrategy,
    InvalidAction,
    NormalStrategy,
)

Opponent = tuple[CreatureFactory, BattleStrategy]


def opponents_header(opponents: list[Opponent]) -> str:
    labels = [
        f"({factory.create_base().name}+{strategy.name})"
        for factory, strategy in opponents
    ]
    return f" [ {', '.join(labels)} ]"


def battle(opponents: list[Opponent]) -> None:
    print("*** Tournament ***")
    print(f"{len(opponents)} opponents involved")
    fighters = [
        (factory.create_base(), strategy)
        for factory, strategy in opponents
    ]
    try:
        for first in range(len(fighters)):
            for second in range(first + 1, len(fighters)):
                creature_one, strategy_one = fighters[first]
                creature_two, strategy_two = fighters[second]
                print()
                print("* Battle *")
                print(creature_one.describe())
                print(" vs.")
                print(creature_two.describe())
                print(" now fight!")
                for line in strategy_one.act(creature_one):
                    print(line)
                for line in strategy_two.act(creature_two):
                    print(line)
    except InvalidAction as error:
        print(f"Battle error, aborting tournament: {error}")


if __name__ == "__main__":
    flame_factory = FlameFactory()
    transform_factory = TransformCreatureFactory()
    normal = NormalStrategy()
    aggressive = AggressiveStrategy()

    tournaments: list[tuple[str, list[Opponent]]] = [
        ("Tournament 0 (basic)", [
            (flame_factory, normal),
            (transform_factory, aggressive),
        ]),
        ("Tournament 1 (error)", [
            (transform_factory, aggressive),
            (flame_factory, aggressive),
        ]),
    ]

    for index, (title, opponents) in enumerate(tournaments):
        if index > 0:
            print()
        print(title)
        print(opponents_header(opponents))
        battle(opponents)
