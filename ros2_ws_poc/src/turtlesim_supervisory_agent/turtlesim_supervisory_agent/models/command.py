from enum import Enum, EnumMeta

class MetaEnum(EnumMeta):
    def __contains__(cls, item):
        try:
            cls(item)
        except ValueError:
            return False
        return True    

class Command(Enum, metaclass=MetaEnum):
  CLEAN = "clean" # begin the cleaning algorithm
  HALT = "halt" # stop everything and wait for further instructions
  DOCK = "dock" # go to the docking station and recharge if needed
