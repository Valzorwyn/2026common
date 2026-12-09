from abc import ABC, abstractmethod

from ex3 import Creature, TransformCapability
from .exception import InvalidAction


class BattleStrategy(ABC):
    def __init__(self, name: str) -> None:
        super().__init__()
        self.name = name

    @abstractmethod
    def act(self, creature: Creature) -> list[str]:
        pass

    @abstractmethod
    def is_valid(self, creature: Creature) -> bool:
        pass


class NormalStrategy(BattleStrategy):
    def __init__(self) -> None:
        super().__init__("Normal")

    def act(self, creature: Creature) -> list[str]:
        return [creature.attack()]

    def is_valid(self, creature: Creature) -> bool:
        return True


class AggressiveStrategy(BattleStrategy):
    def __init__(self) -> None:
        super().__init__("Aggressive")

    def act(self, creature: Creature) -> list[str]:
        if not isinstance(creature, TransformCapability):
            raise InvalidAction(f"Invalid Creature {creature.name!r} "
                                "for this aggressive strategy")
        return [creature.transform(), creature.attack(), creature.revert()]

    def is_valid(self, creature: Creature) -> bool:
        return isinstance(creature, TransformCapability)
