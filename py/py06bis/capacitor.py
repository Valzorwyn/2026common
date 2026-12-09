from ex3 import TransformCapability, TransformCreatureFactory


if __name__ == "__main__":
    factory = TransformCreatureFactory()

    print("Testing Creature with transform capability")
    for label, creature in (
        ("base", factory.create_base()),
        ("evolved", factory.create_evolved()),
    ):
        print(f" {label}:")
        print(creature.describe())
        print(creature.attack())
        if isinstance(creature, TransformCapability):
            print(creature.transform())
            print(creature.attack())
            print(creature.revert())
