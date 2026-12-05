"""
Identifiers for complex item parent structures.
Defined separately from item_parents to avoid a circular import
item_names -> item_parent_names -> item_tables -> item_parents
"""

# Terran
DOMINION_TROOPER_WEAPONS = "Dominion Trooper Weapons"
INFANTRY_UNITS = "Infantry Units"
INFANTRY_WEAPON_UNITS = "Infantry Weapon Units"
ORBITAL_COMMAND_AND_PLANETARY = "Orbital Command Abilities + Planetary Fortress"  # MULE | Scan | Supply Drop
HELLION_OR_HELLBAT = "Hellion or Hellbat Aspect"
SIEGE_TANK_AND_TRANSPORT = "Siege Tank + Transport"
SIEGE_TANK_AND_MEDIVAC = "Siege Tank + Medivac"
SHOCK_DIVISION_AND_MEDIVAC = "Shock Division + Medivac"
SPIDER_MINE_SOURCE = "Spider Mine Source"
STARSHIP_UNITS = "Starship Units"
STARSHIP_WEAPON_UNITS = "Starship Weapon Units"
VEHICLE_UNITS = "Vehicle Units"
VEHICLE_WEAPON_UNITS = "Vehicle Weapon Units"
TERRAN_MERCENARIES = "Terran Mercenaries"
NUKE_SOURCE = "Nuke Source"
ROYAL_GUARD_UNITS = "Royal Guard Units"

# Zerg
ANY_NYDUS_WORM = "Any Nydus Worm"
BANELING_SOURCE = "Any Baneling Source"  # Baneling aspect | Kerrigan Spawn Banelings
SCOURGE_SOURCE = "Any Scourge Source"  # Scouuge | Spawn Scourge
CREEP_TUMOR_SOURCE = "Any Source of Creep Tumors"  # Swarm Queen | Overseer | Echidna Wurm
HIVE_QUEEN_OR_SWARM_QUEEN = "Hive Queen | Swarm Queen"
INFESTED_UNITS = "Infested Units"
INFESTED_FACTORY_OR_STARPORT = "Infested Factory or Starport"
MORPH_SOURCE_AIR = "Air Morph Source"  # Morphling | Mutalisk | Corruptor
MORPH_SOURCE_ROACH = "Roach Morph Source"  # Morphling | Roach
MORPH_SOURCE_ZERGLING = "Zergling Morph Source"  # Morphling | Zergling
MORPH_SOURCE_HYDRALISK = "Hydralisk Morph Source"  # Morphling | Hydralisk
MORPH_SOURCE_ULTRALISK = "Ultralisk Morph Source"  # Morphling | Ultralisk
MORPH_FROM_HYDRALISK = "Lurker | Impaler"
MORPH_GREATER_SPIRE = "Brood Lord | Guardian | Devourer | Viper"
ZERG_UPROOTABLE_BUILDINGS = "Zerg Uprootable Buildings"
ZERG_MELEE_ATTACKER = "Zerg Melee Attacker"
ZERG_MISSILE_ATTACKER = "Zerg Missile Attacker"
ZERG_CARAPACE_UNIT = "Zerg Carapace Unit"
ZERG_FLYING_UNIT = "Zerg Flying Unit"
ZERG_MERCENARIES = "Zerg Mercenaries"
ZERG_OUROBOUROS_CONDITION = "Zerg Ourobouros Condition"

# Protoss
ARCHON_SOURCE = "Any Archon Source"
CARRIER_CLASS = "Carrier Class"
CARRIER_OR_TRIREME = "Carrier | Trireme"
DARK_ARCHON_SOURCE = "Dark Archon Source"
DARK_TEMPLAR_CLASS = "Dark Templar Class"
STORM_CASTER = "Storm Caster"
IMMORTAL_OR_ANNIHILATOR = "Immortal | Annihilator"
PHOENIX_CLASS = "Phoenix Class"
SENTRY_CLASS = "Sentry Class"
SENTRY_CLASS_OR_SHIELD_BATTERY = "Sentry Class | Shield Battery"
STALKER_CLASS = "Stalker Class"
SUPPLICANT_AND_ASCENDANT = "Supplicant + Ascendant"
VOID_RAY_CLASS = "Void Ray Class"
ZEALOT_OR_SENTINEL_OR_CENTURION = "Zealot | Sentinel | Centurion"
PROTOSS_STATIC_DEFENSE = "Protoss Static Defense"
PROTOSS_ATTACKING_BUILDING = "Protoss Attacking Structure"
MOTHERSHIP = "Mothership Class"
SCOUT_CLASS = "Scout Class"
SCOUT_OR_OPPRESSOR_OR_MISTWING = "Scout | Oppressor | Mist Wing"
FLEET_BEACON_UNITS = "Fleet Beacon Units" # Carrier | Skylord | Trireme | Tempest | Arbiter | Mothership
ROBOTICS_BAY_UNITS = "Robotics Bay Units" # Colossus | Wrathwalker | Reaver
TEMPLAR_ARCHIVE_UNITS = "Templar Archive Units" # High Templar | Signifier | Ascendant | Dark Archon
DARK_SHRINE_UNITS = "Dark Shrine Units" # Dark Templar | Avenger | Blood Hunter
