from enum import Enum, EnumMeta

class MetaEnum(EnumMeta):
  def __contains__(cls, item):
      try:
          cls(item)
      except ValueError:
          return False
      return True    

class RobotStatus(Enum, metaclass=MetaEnum):
  IDLE = "idle" # not moving due to lack of instructions or the necessity to recharge
  HALTED = "halted" # explicitly halted, will not move until further instructions
  MOVING_TO_CLEAN = "moving_to_clean"
  CLEANING = "cleaning"
  MOVING_TO_CHARGING_DOCK = "moving_to_charging_dock"
  CHARGING = "charging"
