from enum import Enum, EnumMeta

class MetaEnum(EnumMeta):
    def __contains__(cls, item):
        try:
            cls(item)
        except ValueError:
            return False
        return True    

class Command(Enum, metaclass=MetaEnum):
  START = "start"
  STOP = "stop"