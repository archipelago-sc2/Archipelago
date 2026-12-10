"""
Contains descriptions for Starcraft 2 items.
"""
import inspect

from . import item_tables, item_names

WEAPON_ARMOR_UPGRADE_NOTE = inspect.cleandoc("""
    Must be researched during the mission if the mission type isn't set to auto-unlock generic upgrades.
""")
GENERIC_UPGRADE_TEMPLATE = "Increases {} of {} {}.\n" + WEAPON_ARMOR_UPGRADE_NOTE
TERRAN = "Terran"
ZERG = "Zerg"
PROTOSS = "Protoss"

LASER_TARGETING_SYSTEMS_DESCRIPTION = "Increases vision by 2 and weapon range by 1."
STIMPACK_SMALL_COST = 10
STIMPACK_LARGE_COST = 20
STIMPACK_TEMPLATE = inspect.cleandoc("""
    Increases unit movement and attack speed for 15 seconds. Injures the unit for {} life.
    Combines with Medpack into Super Stimpack.
""")
STIMPACK_SMALL_DESCRIPTION = STIMPACK_TEMPLATE.format(STIMPACK_SMALL_COST)
STIMPACK_LARGE_DESCRIPTION = STIMPACK_TEMPLATE.format(STIMPACK_LARGE_COST)
MEDPACK_SMALL_HEAL = 30
MEDPACK_LARGE_HEAL = 60
MEDPACK_TEMPLATE = inspect.cleandoc("""
    Heals the unit for {} life over 2 seconds.
    Combines with Stimpack into Super Stimpack.
""")
MEDPACK_SMALL_DESCRIPTION = MEDPACK_TEMPLATE.format(MEDPACK_SMALL_HEAL)
MEDPACK_LARGE_DESCRIPTION = MEDPACK_TEMPLATE.format(MEDPACK_LARGE_HEAL)
SMART_SERVOS_DESCRIPTION = "Increases transformation speed between modes."
INTERNAL_TECH_MODULE_DESCRIPTION_TEMPLATE = "{} can be trained from a {} without an attached Tech Lab."
CLOAK_DESCRIPTION_TEMPLATE = "Allows {} to use the Cloak ability."

DISPLAY_NAME_BROOD_LORD = "Brood Lord"
DISPLAY_NAME_CLOAKED_ASSASSIN = "Dark Templar, Avenger, and Blood Hunter"
DISPLAY_NAME_WORMS = "Nydus Worm and Echidna Worm"
DISPLAY_NAME_NUKES = "Nuclear Missile"

GENERIC_KEY_DESC = "Unlocks a part of the mission order."

resource_efficiency_cost_reduction = {
    item_names.REAPER:        (0, 50, 0),
    item_names.MEDIC:         (25, 25, 1),
    item_names.FIREBAT:       (50, 0, 1),
    item_names.GOLIATH:       (50, 0, 1),
    item_names.SIEGE_TANK:    (0, 25, 1),
    item_names.DIAMONDBACK:   (0, 50, 1),
    item_names.PREDATOR:      (0, 75, 1),
    item_names.WARHOUND:      (75, 0, 0),
    item_names.HERC:          (25, 25, 1),
    item_names.WRAITH:        (0, 50, 0),
    item_names.GHOST:         (25, 25, 0),
    item_names.SPECTRE:       (25, 25, 0),
    item_names.RAVEN:         (0, 50, 0),
    item_names.CYCLONE:       (25, 50, 1),
    item_names.WIDOW_MINE:    (0, 25, 1),
    item_names.LIBERATOR:     (0, 25, 0),
    item_names.VALKYRIE:      (100, 25, 1),
    item_names.MEDIVAC:       (0, 50, 0),
    item_names.DEVASTATOR_TURRET: (50, 0, 0),
    item_names.MISSILE_TURRET: (25, 0, 0),
    DISPLAY_NAME_NUKES:       (25, 50, 0),
    item_names.SCOURGE:       (0, 50, 0),
    item_names.HYDRALISK:     (25, 25, 1),
    item_names.SWARM_HOST:    (100, 25, 0),
    item_names.ULTRALISK:     (100, 0, 2),
    item_names.ABERRATION:    (50, 25, 0),
    item_names.CORRUPTOR:     (50, 25, 0),
    DISPLAY_NAME_BROOD_LORD:  (0, 75, 0),
    item_names.SWARM_QUEEN:   (0, 25, 0),
    item_names.ARBITER:       (50, 0, 0),
    item_names.REAVER:        (50, 25, 1),
    item_names.DARK_TEMPLAR:  (0, 50, 0),
    item_names.SCOUT:         (75, 25, 0),
    item_names.DESTROYER:     (50, 25, 1),
    DISPLAY_NAME_WORMS:       (25, 25, 0),
    item_names.ANNIHILATOR:   (25, 0, 1),
    item_names.DRAGOON:       (0, 50, 0),
    item_names.SKIRMISHER:    (25, 25, 0),

    # Frightful Fleshwelder
    item_names.INFESTED_SIEGE_TANK:   (0, 25, 0),
    item_names.INFESTED_DIAMONDBACK:  (50, 0, 0),
    item_names.INFESTED_BANSHEE:      (25, 0, 0),
    item_names.INFESTED_LIBERATOR:    (0, 25, 0),

    # War Council
    item_names.CENTURION:     (0, 40, 0),
    item_names.SENTINEL:      (60, 0, 1),
}

op_re_cost_reduction = {
    item_names.GHOST:   (100, 50, 1),
    item_names.SPECTRE: (100, 50, 1),
    item_names.REAVER:  (50, 75, 1),
    item_names.SCOUT:   (50, 0, 1),
}


def _get_resource_efficiency_desc(item_name: str, reduction_map: dict = resource_efficiency_cost_reduction) -> str:
    cost = reduction_map[item_name]
    parts = [f"{cost[0]} minerals"] if cost[0] else []
    parts += [f"{cost[1]} gas"] if cost[1] else []
    parts += [f"{cost[2]} supply"] if cost[2] else []
    assert parts, f"{item_name} doesn't reduce cost by anything"
    if len(parts) == 1:
        amount = parts[0]
    elif len(parts) == 2:
        amount = " and ".join(parts)
    else:
        amount = ", ".join(parts[:-1]) + ", and " + parts[-1]
    return (f"Reduces {item_name} cost by {amount}.")



def _get_start_and_max_energy_desc(unit_name_plural: str, starting_amount_increase: int = 150, maximum_amount_increase: int = 50) -> str:
    return f"{unit_name_plural} gain +{starting_amount_increase} starting energy and +{maximum_amount_increase} maximum energy."


def _ability_desc(unit_name_plural: str, ability_name: str, ability_description: str = '') -> str:
    if ability_description:
        suffix = f", \nwhich {ability_description}"
    else:
        suffix = ""
    return f"{unit_name_plural} gain the {ability_name} ability{suffix}."


item_descriptions = {
    item_names.MARINE: "General-purpose infantry.",
    item_names.MEDIC: "Support trooper. Heals nearby biological units.",
    item_names.FIREBAT: "Specialized anti-infantry attacker.",
    item_names.MARAUDER: "Heavy assault infantry.",
    item_names.REAPER: "Raider. Capable of jumping up and down cliffs. Throws explosive mines.",
    item_names.HELLION: "Fast scout. Has a flame attack that damages all enemy units in its line of fire.",
    item_names.VULTURE: "Fast skirmish unit. Can use the Spider Mine ability.",
    item_names.GOLIATH: "Heavy-fire support unit.",
    item_names.DIAMONDBACK: "Fast, high-damage hovertank. Rail Gun can fire while the Diamondback is moving.",
    item_names.SIEGE_TANK: "Heavy tank. Long-range artillery in Siege Mode.",
    item_names.MEDIVAC: "Air transport. Heals nearby biological units.",
    item_names.WRAITH: "Highly mobile flying unit. Excellent at surgical strikes.",
    item_names.VIKING: inspect.cleandoc("""
        Durable support flyer. Loaded with strong anti-capital air missiles.
        Can switch into Assault Mode to attack ground units.
    """),
    item_names.BANSHEE: "Tactical-strike aircraft.",
    item_names.BATTLECRUISER: "Powerful warship.",
    item_names.GHOST: "Infiltration unit. Can use Snipe and Cloak abilities. Can also call down Tactical Nukes.",
    item_names.SPECTRE: inspect.cleandoc("""
        Infiltration unit. Can use Ultrasonic Pulse, Psionic Lash, and Cloak.
        Can also call down Tactical Nukes.
    """),
    item_names.THOR: "Heavy assault mech.",
    item_names.DOMINION_TROOPER: inspect.cleandoc("""
        General-purpose infantry. Can be outfitted with a B-2 High-Cal LMG, effective against all units.
        Can equip other weapons for different combat situations, if available.
    """),
    item_names.HERC: "Front-line infantry. Can use Grapple.",
    item_names.WIDOW_MINE: inspect.cleandoc("""
        Robotic mine. Launches missiles at nearby enemy units while burrowed.
        Attacks deal splash damage in a small area around the target.
        Widow Mine is revealed when Sentinel Missile is on cooldown.
    """),
    item_names.CYCLONE: "Mobile assault vehicle. Can use Lock On to quickly fire while moving.",
    item_names.WARHOUND: "Anti-vehicle mech. Haywire missiles do bonus damage to mechanical units.",
    item_names.LIBERATOR: inspect.cleandoc("""
        Artillery fighter. Loaded with missiles that deal area damage to enemy air targets.
        Can switch into Defender Mode to provide siege support.
    """),
    item_names.VALKYRIE: inspect.cleandoc("""
        Advanced anti-aircraft fighter.
        Able to use cluster missiles that deal area damage to air targets.
    """),
    item_names.SKY_FURY: inspect.cleandoc("""
        Durable Royal Guard support flyer. Loaded with strong anti-capital air missiles.
        Can switch into Assault Mode to attack ground units.
    """),
    item_names.SON_OF_KORHAL: "Royal Guard general-purpose infantry.",
    item_names.FIELD_RESPONSE_THETA: "Royal Guard support trooper. Heals nearby biological units.",
    item_names.AEGIS_GUARD: "Royal Guard heavy assault infantry.",
    item_names.EMPERORS_SHADOW: "Royal Guard specialist. Can use Pyrokinetic Immolation and EMP Blast abilities.\nCan call down Tactical missiles.",
    item_names.BULWARK_COMPANY: "Royal Guard heavy-fire support unit.",
    item_names.SHOCK_DIVISION: "Royal Guard heavy tank. Long-range artillery in Siege Mode.",
    item_names.BLACKHAMMER: "Royal Guard heavy assault mech.",
    item_names.WINGED_NIGHTMARE: "Highly mobile Royal Guard fighter. Excellent at surgical strikes.",
    item_names.NIGHT_WOLF: "Royal Guard tactical-strike aircraft.",
    item_names.CRIMSON_SERAPH: inspect.cleandoc("""
        Royal Guard artillery fighter. Loaded with missiles that deal area damage to enemy air targets.
        Can switch into Defender Mode to provide siege support.
    """),
    item_names.PRIDE_OF_AUGUSTGRAD: "Powerful Royal Guard warship.",
    item_names.PROGRESSIVE_TERRAN_INFANTRY_WEAPON: GENERIC_UPGRADE_TEMPLATE.format("damage", TERRAN, "infantry"),
    item_names.PROGRESSIVE_TERRAN_INFANTRY_ARMOR: GENERIC_UPGRADE_TEMPLATE.format("armor", TERRAN, "infantry"),
    item_names.PROGRESSIVE_TERRAN_VEHICLE_WEAPON: GENERIC_UPGRADE_TEMPLATE.format("damage", TERRAN, "vehicles"),
    item_names.PROGRESSIVE_TERRAN_VEHICLE_ARMOR: GENERIC_UPGRADE_TEMPLATE.format("armor", TERRAN, "vehicles"),
    item_names.PROGRESSIVE_TERRAN_SHIP_WEAPON: GENERIC_UPGRADE_TEMPLATE.format("damage", TERRAN, "starships"),
    item_names.PROGRESSIVE_TERRAN_SHIP_ARMOR: GENERIC_UPGRADE_TEMPLATE.format("armor", TERRAN, "starships"),
    item_names.PROGRESSIVE_TERRAN_WEAPON_UPGRADE: GENERIC_UPGRADE_TEMPLATE.format("damage", TERRAN, "units"),
    item_names.PROGRESSIVE_TERRAN_ARMOR_UPGRADE: GENERIC_UPGRADE_TEMPLATE.format("armor", TERRAN, "units"),
    item_names.PROGRESSIVE_TERRAN_INFANTRY_UPGRADE: GENERIC_UPGRADE_TEMPLATE.format("damage and armor", TERRAN, "infantry"),
    item_names.PROGRESSIVE_TERRAN_VEHICLE_UPGRADE: GENERIC_UPGRADE_TEMPLATE.format("damage and armor", TERRAN, "vehicles"),
    item_names.PROGRESSIVE_TERRAN_SHIP_UPGRADE: GENERIC_UPGRADE_TEMPLATE.format("damage and armor", TERRAN, "starships"),
    item_names.PROGRESSIVE_TERRAN_WEAPON_ARMOR_UPGRADE: GENERIC_UPGRADE_TEMPLATE.format("damage and armor", TERRAN, "units"),
    item_names.BUNKER_PROJECTILE_ACCELERATOR: "Increases range of all units in the Bunker by 1.",
    item_names.BUNKER_NEOSTEEL_BUNKER: "Increases the number of Bunker slots by 2.",
    item_names.BUNKER_EMERGENCY_PROVISIONS: "Units loaded into Bunkers no longer use supply.",
    item_names.MISSILE_TURRET_TITANIUM_HOUSING: "Increases Missile Turret life by 75.",
    item_names.MISSILE_TURRET_HELLSTORM_BATTERIES: "The Missile Turret unleashes an additional flurry of missiles with each attack.",
    item_names.SCV_ADVANCED_CONSTRUCTION: "Multiple SCVs can construct a structure, reducing its construction time.",
    item_names.SCV_DUAL_FUSION_WELDERS: "SCVs repair twice as fast.",
    item_names.SCV_CONSTRUCTION_JUMP_JETS: "Allows SCVs to jump up and down cliffs.",
    item_names.SCV_CAUTERIZER: "Allows SCVs to repair non-mechanical units.",
    item_names.SCV_RESOURCEFUL: "SCV repairs no longer cost resources.",
    item_names.PROGRESSIVE_FIRE_SUPPRESSION_SYSTEM: inspect.cleandoc("""
        Level 1: While on low health, Terran structures are repaired to half health instead of burning down.
        Level 2: Terran structures are repaired to full health instead of half health.
    """),
    item_names.PROGRESSIVE_ORBITAL_COMMAND: inspect.cleandoc("""
        Deprecated. Replaced by Scanner Sweep, MULE, and Orbital Module (Planetary Fortress)
        Level 1: Allows Command Centers to use Scanner Sweep and Calldown: MULE abilities.
        Level 2: Orbital Command abilities work even in Planetary Fortress mode.
    """),
    item_names.JUGGERNAUT_THRUSTERS: "Increases the movement speed of flying Terran buildings.",
    item_names.SUPPLY_DEPOT_COVERT_STOCKS: "Supply Depots are cloaked while lowered.",
    item_names.MARINE_STIMPACK: STIMPACK_SMALL_DESCRIPTION,
    item_names.MARINE_MEDPACK: MEDPACK_SMALL_DESCRIPTION,
    item_names.MARINE_COMBAT_SHIELD: "Increases Marine life by 10.",
    item_names.MARINE_LASER_TARGETING_SYSTEM: LASER_TARGETING_SYSTEMS_DESCRIPTION,
    item_names.MARINE_MAGRAIL_MUNITIONS: "Deals 20 damage to target unit. Autocast on attack with a cooldown.",
    item_names.MARINE_OPTIMIZED_LOGISTICS: "Increases Marine training speed.",
    item_names.MARINE_U_238_SHELLS: "Vanilla baseline upgrade. Increases Marine attack range by 1.",
    item_names.MEDIC_ADVANCED_MEDIC_FACILITIES: INTERNAL_TECH_MODULE_DESCRIPTION_TEMPLATE.format("Medics", "Barracks"),
    item_names.MEDIC_STABILIZER_MEDPACKS: "Increases Medic heal speed. Reduces the amount of energy required for each heal.",
    item_names.FIREBAT_INCINERATOR_GAUNTLETS: "Increases Firebat's damage radius by 40%.",
    item_names.FIREBAT_JUGGERNAUT_PLATING: "Increases Firebat's armor by 2.",
    item_names.MARAUDER_CONCUSSIVE_SHELLS: "Marauder attack temporarily slows all units in target area.",
    item_names.MARAUDER_KINETIC_FOAM: "Increases Marauder life by 25.",
    item_names.REAPER_U238_ROUNDS: inspect.cleandoc("""
        Increases Reaper pistol attack range by 1.
        Reaper pistols do additional 3 damage to Light Armor.
    """),
    item_names.REAPER_G4_CLUSTERBOMB: "Timed explosive that does heavy area damage.",
    item_names.CYCLONE_MAG_FIELD_ACCELERATORS: "Increases Cyclone Lock-On damage.",
    item_names.CYCLONE_MAG_FIELD_LAUNCHERS: "Increases Cyclone attack range by 2.",
    item_names.MEDIC_RESTORATION: _ability_desc("Medics", "Restoration", "removes negative status effects from a target allied unit"),
    item_names.MEDIC_OPTICAL_FLARE: _ability_desc("Medics", "Optical Flare", "reduces vision range of target enemy unit. Disables detection"),
    item_names.MEDIC_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.MEDIC),
    item_names.FIREBAT_STIMPACK: STIMPACK_LARGE_DESCRIPTION,
    item_names.FIREBAT_MEDPACK: MEDPACK_LARGE_DESCRIPTION,
    item_names.FIREBAT_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.FIREBAT),
    item_names.MARAUDER_STIMPACK: STIMPACK_LARGE_DESCRIPTION,
    item_names.MARAUDER_MEDPACK: MEDPACK_LARGE_DESCRIPTION,
    item_names.MARAUDER_LASER_TARGETING_SYSTEM: LASER_TARGETING_SYSTEMS_DESCRIPTION,
    item_names.MARAUDER_MAGRAIL_MUNITIONS: "Deals 50 damage to target unit. Autocast on attack with a cooldown.",
    item_names.MARAUDER_INTERNAL_TECH_MODULE: INTERNAL_TECH_MODULE_DESCRIPTION_TEMPLATE.format("Marauders", "Barracks"),
    item_names.SCV_HOSTILE_ENVIRONMENT_ADAPTATION: "Increases SCV life by 15 and attack speed slightly.",
    item_names.MEDIC_ADAPTIVE_MEDPACKS: "Allows Medics to heal mechanical and air units.",
    item_names.MEDIC_NANO_PROJECTOR: "Increases Medic heal range by 2.",
    item_names.FIREBAT_INFERNAL_PRE_IGNITER: "Firebats do an additional 4 damage to Light Armor.",
    item_names.FIREBAT_KINETIC_FOAM: "Increases Firebat life by 100.",
    item_names.FIREBAT_NANO_PROJECTORS: "Increases Firebat attack range by 2.",
    item_names.MARAUDER_JUGGERNAUT_PLATING: "Increases Marauder's armor by 2.",
    item_names.REAPER_JET_PACK_OVERDRIVE: inspect.cleandoc("""
        Allows the Reaper to fly for 10 seconds.
        While flying, the Reaper can attack air units.
    """),
    item_names.HELLION_INFERNAL_PLATING: "Increases Hellion and Hellbat armor by 2.",
    item_names.VULTURE_JERRYRIGGED_PATCHUP: "Vultures regenerate life.",
    item_names.GOLIATH_SHAPED_HULL: "Increases Goliath life by 25.",
    item_names.GOLIATH_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.GOLIATH),
    item_names.GOLIATH_INTERNAL_TECH_MODULE: INTERNAL_TECH_MODULE_DESCRIPTION_TEMPLATE.format("Goliaths", "Factory"),
    item_names.SIEGE_TANK_SHAPED_HULL: "Increases Siege Tank life by 25.",
    item_names.SIEGE_TANK_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.SIEGE_TANK),
    item_names.PREDATOR_CLOAK: "Allows Predators to briefly cloak. Predators ignore unit collision while cloaked.",
    item_names.PREDATOR_CHARGE: "Allows Predators to intercept enemy ground units, and applies an AoE slow on arrival.",
    item_names.MEDIVAC_SCATTER_VEIL: "Medivacs get 100 shields.",
    item_names.REAPER_STIMPACK: STIMPACK_SMALL_DESCRIPTION,
    item_names.REAPER_MEDPACK: MEDPACK_SMALL_DESCRIPTION,
    item_names.REAPER_LASER_TARGETING_SYSTEM: LASER_TARGETING_SYSTEMS_DESCRIPTION,
    item_names.REAPER_ADVANCED_CLOAKING_FIELD: "Reapers are permanently cloaked.",
    item_names.REAPER_SPIDER_MINES: "Allows Reapers to lay Spider Mines. 3 charges per Reaper.",
    item_names.REAPER_COMBAT_DRUGS: "Reapers regenerate life while out of combat.",
    item_names.HELLION_HELLBAT: "Allows building Hellbats. Allows Hellions to transform into Hellbats.",
    item_names.HELLION_SMART_SERVOS: "Transforms faster between modes. Hellions can attack while moving.",
    item_names.HELLION_OPTIMIZED_LOGISTICS: "Increases Hellion and Hellbat training speed.",
    item_names.HELLION_JUMP_JETS: inspect.cleandoc("""
        Increases movement speed in Hellion mode.
        In Hellbat mode, launches the Hellbat toward enemy ground units and briefly stuns them.
    """),
    item_names.HELLION_STIMPACK: STIMPACK_LARGE_DESCRIPTION,
    item_names.HELLION_MEDPACK: MEDPACK_LARGE_DESCRIPTION,
    item_names.VULTURE_ION_THRUSTERS: "Increases Vulture movement speed.",
    item_names.VULTURE_AUTO_LAUNCHERS: "Allows Vultures to attack while moving.",
    item_names.SPIDER_MINE_HIGH_EXPLOSIVE_MUNITION: "Increases Spider mine damage.",
    item_names.GOLIATH_JUMP_JETS: "Allows Goliaths to jump up and down cliffs.",
    item_names.GOLIATH_OPTIMIZED_LOGISTICS: "Increases Goliath training speed.",
    item_names.DIAMONDBACK_HYPERFLUXOR: "Increases Diamondback attack speed.",
    item_names.DIAMONDBACK_BURST_CAPACITORS: inspect.cleandoc("""
        While not attacking, the Diamondback charges its weapon.
        The next attack does 10 additional damage.
    """),
    item_names.DIAMONDBACK_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.DIAMONDBACK),
    item_names.SIEGE_TANK_JUMP_JETS: inspect.cleandoc("""
        Repositions Siege Tank to a target location.
        Can be used in either mode and to jump up and down cliffs.
    """),
    item_names.SIEGE_TANK_SPIDER_MINES: "Allows Siege Tanks to lay Spider Mines. Lays 3 Spider Mines at once. 3 charges.",
    item_names.SIEGE_TANK_SMART_SERVOS: SMART_SERVOS_DESCRIPTION,
    item_names.SIEGE_TANK_GRADUATING_RANGE: inspect.cleandoc("""
        Increases the Siege Tank's attack range by 1 every 3 seconds while in Siege Mode,
        up to a maximum of 5 additional range.
    """),
    item_names.SIEGE_TANK_LASER_TARGETING_SYSTEM: LASER_TARGETING_SYSTEMS_DESCRIPTION,
    item_names.SIEGE_TANK_ADVANCED_SIEGE_TECH: "Siege Tanks gain +3 armor in Siege Mode.",
    item_names.SIEGE_TANK_INTERNAL_TECH_MODULE: INTERNAL_TECH_MODULE_DESCRIPTION_TEMPLATE.format("Siege Tanks", "Factory"),
    item_names.SIEGE_TANK_SERVO_COOLANT: "Vanilla baseline upgrade. Removes the cooldown on the Siege Tank's siege and unsiege abilities.",
    item_names.PREDATOR_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.PREDATOR),
    item_names.MEDIVAC_EXPANDED_HULL: "Increases Medivac cargo space by 4.",
    item_names.MEDIVAC_AFTERBURNERS: "Ability. Temporarily increases the Medivac's movement speed by 70%.",
    item_names.WRAITH_PULSE_AMPLIFIER: inspect.cleandoc("""
        While moving, Wraiths deal 100% more damage with Gemini Missiles and
        200% more damage with Burst Lasers.
    """),
    item_names.VIKING_SMART_SERVOS: SMART_SERVOS_DESCRIPTION,
    item_names.VIKING_ANTI_MECHANICAL_MUNITION: "Increases Viking damage to mechanical units while in Assault Mode.",
    item_names.DIAMONDBACK_MAGLEV_PROPULSION: "Increases Diamondback movement speed.",
    item_names.WARHOUND_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.WARHOUND),
    item_names.WARHOUND_AXIOM_PLATING: "Increases Warhound armor by 2.",
    item_names.WARHOUND_DEPLOY_TURRET: "Each Warhound can deploy a single-use Auto-Turret.",
    item_names.WARHOUND_BRAWLER_CONFIGURATION: inspect.cleandoc("""
        Allows Warhounds to enter Brawler mode.
        Grants damage reduction and a stronger melee attack.
        Deactivates the Railgun.
    """),
    item_names.WARHOUND_JUMP_JETS:inspect.cleandoc("""
        Allows Warhounds to jump towards enemies.
        Slows nearby enemies on impact.
    """),
    item_names.HERC_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.HERC),
    item_names.HERC_JUGGERNAUT_PLATING: "Increases HERC armor by 2.",
    item_names.HERC_KINETIC_FOAM: "Increases HERC life by 50.",
    item_names.REAPER_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.REAPER),
    item_names.REAPER_BALLISTIC_FLIGHTSUIT: "Increases Reaper life by 10.",
    item_names.SIEGE_TANK_TRANSPORT_HOOK: "Allows Siege Tanks to be transported in Siege Mode.",
    item_names.SIEGE_TANK_ALLTERRAIN_TREADS: "Increases movement speed of Siege Tanks in Tank Mode.",
    item_names.MEDIVAC_RAPID_REIGNITION_SYSTEMS: "Slightly increases Medivac movement speed. Reduces Medivac's Afterburners ability cooldown.",
    item_names.BATTLECRUISER_BEHEMOTH_REACTOR: "All Battlecruiser spells require 25 less energy to cast.",
    item_names.THOR_RAPID_RELOAD: "Increases Thor's ground attack speed.",
    item_names.LIBERATOR_GUERILLA_MISSILES: "Liberators in Fighter Mode apply an attack and movement debuff to enemies they attack.",
    item_names.WIDOW_MINE_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.WIDOW_MINE),
    item_names.HERC_GRAPPLE_PULL: "Allows HERCs to use their grappling gun to pull a ground unit towards the HERC.",
    item_names.COMMAND_CENTER_SCANNER_SWEEP: "Temporarily reveals an area of the map, detecting cloaked and burrowed units.",
    item_names.COMMAND_CENTER_MULE: "Summons a unit that gathers minerals more quickly than regular SCVs. Has timed life.",
    item_names.COMMAND_CENTER_EXTRA_SUPPLIES: "Drops additional supplies, permanently increasing the supply output of the target Supply Depot by 8.",
    item_names.COMMAND_CENTER_TACTICAL_JUMP: "Allows a flying Command Center to warp to a target location anywhere on the map.",
    item_names.HELLION_TWIN_LINKED_FLAMETHROWER: "Doubles the width of the Hellion's flame attack.",
    item_names.HELLION_THERMITE_FILAMENTS: "Hellions and Hellbats do an additional 10 damage to Light Armor.",
    item_names.SPIDER_MINE_CERBERUS_MINE: "Increases trigger and blast radius of Spider Mines.",
    item_names.VULTURE_PROGRESSIVE_REPLENISHABLE_MAGAZINE: inspect.cleandoc("""
        Level 1: Allows Vultures to replace used Spider Mines. Costs 15 minerals.
        Level 2: Replacing used Spider Mines no longer costs minerals.
    """),
    item_names.GOLIATH_MULTI_LOCK_WEAPONS_SYSTEM: "Goliaths can attack both ground and air targets simultaneously.",
    item_names.GOLIATH_ARES_CLASS_TARGETING_SYSTEM: "Increases Goliath ground attack range by 1 and air by 3.",
    item_names.DIAMONDBACK_PROGRESSIVE_TRI_LITHIUM_POWER_CELL: inspect.cleandoc("""
        Level 1: Tri-Lithium Power Cell: Increases Diamondback attack range by 1.
        Level 2: Tungsten Spikes: Increases Diamondback attack range by 3.
    """),
    item_names.DIAMONDBACK_SHAPED_HULL: "Increases Diamondback life by 50.",
    item_names.SIEGE_TANK_MAELSTROM_ROUNDS: "Siege Tanks do an additional 40 damage to the primary target in Siege Mode.",
    item_names.SIEGE_TANK_SHAPED_BLAST: "Reduces splash damage to friendly targets while in Siege Mode by 75%.",
    item_names.MEDIVAC_RAPID_DEPLOYMENT_TUBE: "Medivacs deploy loaded troops almost instantly.",
    item_names.MEDIVAC_ADVANCED_HEALING_AI: "Medivacs can heal two targets at once.",
    item_names.WRAITH_PROGRESSIVE_TOMAHAWK_POWER_CELLS: inspect.cleandoc("""
        Level 1: Tomahawk Power Cells: Increases Wraith starting energy by 100.
        Level 2: Unregistered Cloaking Module: Wraiths do not require energy to cloak and remain cloaked.
    """),
    item_names.WRAITH_DISPLACEMENT_FIELD: "Wraiths evade 20% of incoming attacks while cloaked.",
    item_names.VIKING_RIPWAVE_MISSILES: "Vikings do area damage while in Fighter Mode.",
    item_names.VIKING_PHOBOS_CLASS_WEAPONS_SYSTEM: "Increases Viking attack range by 1 in Assault mode and 2 in Fighter mode.",
    item_names.BANSHEE_PROGRESSIVE_CROSS_SPECTRUM_DAMPENERS: inspect.cleandoc("""
        Level 1: Banshees can remain cloaked twice as long.
        Level 2: Banshees do not require energy to cloak and remain cloaked.
    """),
    item_names.BANSHEE_SHOCKWAVE_MISSILE_BATTERY: "Banshees do area damage in a straight line.",
    item_names.BATTLECRUISER_PROGRESSIVE_MISSILE_PODS: inspect.cleandoc(f"""
        {_ability_desc('Battlecruisers', 'Missile Pods', 'deals damage to air units in a target area')}
        Level 1: Deals 40 damage (+50 vs light).
        Level 2: Deals 110 damage and costs -50 less energy.
    """),
    item_names.BATTLECRUISER_PROGRESSIVE_DEFENSIVE_MATRIX: inspect.cleandoc("""
        Level 1: Spell. For 20 seconds the Battlecruiser gains a shield that can absorb up to 200 damage.
        Level 2: Passive. Battlecruiser gets 200 shields. Can spend energy to fully recharge shields.
    """),
    item_names.GHOST_OCULAR_IMPLANTS: "Increases Ghost sight range by 3 and attack range by 2.",
    item_names.GHOST_CRIUS_SUIT: "Cloak no longer requires energy to activate or maintain.",
    item_names.SPECTRE_PSIONIC_LASH: "Spell. Deals 200 damage to a single target.",
    item_names.SPECTRE_NYX_CLASS_CLOAKING_MODULE: "Cloak no longer requires energy to activate or maintain.",
    item_names.THOR_330MM_BARRAGE_CANNON: inspect.cleandoc("""
        Improves 250mm Strike Cannons ability to deal area damage and stun units in a small area.
        Can be also freely aimed on ground.
    """),
    item_names.THOR_PROGRESSIVE_IMMORTALITY_PROTOCOL: inspect.cleandoc("""
        Level 1: Allows destroyed Thors to be reconstructed on the field. Costs Vespene Gas.
        Level 2: Thors are automatically reconstructed after falling for free.
    """),
    item_names.LIBERATOR_ADVANCED_BALLISTICS: "Increases Liberator range by 3 in Defender Mode.",
    item_names.LIBERATOR_RAID_ARTILLERY: "Allows Liberators to attack structures while in Defender Mode.",
    item_names.WIDOW_MINE_DRILLING_CLAWS: "Allows Widow Mines to burrow and unburrow faster.",
    item_names.WIDOW_MINE_LINGERING_CONCEALMENT: "Widow Mines stay cloaked for 10s after unburrowing.",
    item_names.WIDOW_MINE_DEMOLITION_PAYLOAD: "Allows Widow Mines to attack and damage structures.",
    item_names.MEDIVAC_ADVANCED_CLOAKING_FIELD: "Medivacs are permanently cloaked.",
    item_names.WRAITH_TRIGGER_OVERRIDE: "Wraith attack speed increases by 10% with each attack, up to a maximum of 100%.",
    item_names.WRAITH_LONG_RANGE_TOMAHAWK: "Increases Wraith anti-air attack range by 2.",
    item_names.WRAITH_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.WRAITH),
    item_names.VIKING_SHREDDER_ROUNDS: "Attacks in Assault mode do line splash damage.",
    item_names.VIKING_WILD_MISSILES: "Launches 5 rockets at the target unit. Each rocket does 25 (40 vs armored) damage.",
    item_names.BANSHEE_SHAPED_HULL: "Increases Banshee life by 100.",
    item_names.BANSHEE_ADVANCED_TARGETING_OPTICS: "Increases Banshee attack range by 2 while cloaked.",
    item_names.BANSHEE_DISTORTION_BLASTERS: "Increases Banshee attack damage by 25% while cloaked.",
    item_names.BANSHEE_ROCKET_BARRAGE: _ability_desc("Banshees", "Rocket Barrage", "deals 75 damage to enemy ground units in the target area"),
    item_names.GHOST_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.GHOST),
    item_names.GHOST_BARGAIN_BIN_PRICES: _get_resource_efficiency_desc(item_names.GHOST, op_re_cost_reduction),
    item_names.SPECTRE_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.SPECTRE),
    item_names.SPECTRE_BARGAIN_BIN_PRICES: _get_resource_efficiency_desc(item_names.SPECTRE, op_re_cost_reduction),
    item_names.THOR_BUTTON_WITH_A_SKULL_ON_IT: "Allows Thors to launch nukes.",
    item_names.THOR_LASER_TARGETING_SYSTEM: LASER_TARGETING_SYSTEMS_DESCRIPTION,
    item_names.THOR_LARGE_SCALE_FIELD_CONSTRUCTION: "Allows Thors to be built by SCVs like a structure.",
    item_names.RAVEN_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.RAVEN),
    item_names.RAVEN_DURABLE_MATERIALS: "Extends timed life duration of Raven's summoned objects.",
    item_names.SCIENCE_VESSEL_IMPROVED_NANO_REPAIR: "Nano-Repair no longer requires energy to use.",
    item_names.SCIENCE_VESSEL_MAGELLAN_COMPUTATION_SYSTEMS: "Science Vessel can use Nano-Repair at two targets at once.",
    item_names.CYCLONE_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.CYCLONE),
    item_names.BANSHEE_HYPERFLIGHT_ROTORS: "Increases Banshee movement speed.",
    item_names.BANSHEE_LASER_TARGETING_SYSTEM: LASER_TARGETING_SYSTEMS_DESCRIPTION,
    item_names.BANSHEE_INTERNAL_TECH_MODULE: INTERNAL_TECH_MODULE_DESCRIPTION_TEMPLATE.format("Banshees", "Starport"),
    item_names.BATTLECRUISER_TACTICAL_JUMP: "Allows Battlecruisers to warp to a target location anywhere on the map.",
    item_names.BATTLECRUISER_CLOAK: CLOAK_DESCRIPTION_TEMPLATE.format("Battlecruisers"),
    item_names.BATTLECRUISER_ATX_LASER_BATTERY: inspect.cleandoc("""
        Battlecruisers can attack while moving,
        do the same damage to both ground and air targets, and fire faster.
    """),
    item_names.BATTLECRUISER_OPTIMIZED_LOGISTICS: "Increases Battlecruiser training speed.",
    item_names.BATTLECRUISER_INTERNAL_TECH_MODULE: INTERNAL_TECH_MODULE_DESCRIPTION_TEMPLATE.format("Battlecruisers", "Starport"),
    item_names.GHOST_EMP_ROUNDS: inspect.cleandoc("""
        Spell. Does 100 damage to shields and drains all energy from units in the targeted area.
        Cloaked units hit by EMP are revealed for a short time.
    """),
    item_names.GHOST_LOCKDOWN: "Spell. Stuns a target mechanical unit for a long time.",
    item_names.SPECTRE_IMPALER_ROUNDS: "Spectres do additional damage to armored targets.",
    item_names.THOR_PROGRESSIVE_HIGH_IMPACT_PAYLOAD: inspect.cleandoc(f"""
        Level 1: Allows Thors to transform in order to use an alternative air attack.
        Level 2: {SMART_SERVOS_DESCRIPTION}
    """),
    item_names.RAVEN_BIO_MECHANICAL_REPAIR_DRONE: "Spell. Deploys a drone that can heal biological or mechanical units.",
    item_names.RAVEN_SPIDER_MINES: "Spell. Deploys 3 Spider Mines to a target location.",
    item_names.RAVEN_RAILGUN_TURRET: "Spell. Allows Ravens to deploy an advanced Auto-Turret, that can attack enemy ground units in a straight line.",
    item_names.RAVEN_HUNTER_SEEKER_WEAPON: "Allows Ravens to attack with a Hunter-Seeker weapon.",
    item_names.RAVEN_INTERFERENCE_MATRIX: "Spell. Target enemy Mechanical or Psionic unit can't attack or use abilities for a short duration.",
    item_names.RAVEN_ANTI_ARMOR_MISSILE: "Spell. Decreases target and nearby enemy units armor by 2.",
    item_names.RAVEN_INTERNAL_TECH_MODULE: INTERNAL_TECH_MODULE_DESCRIPTION_TEMPLATE.format("Ravens", "Starport"),
    item_names.SCIENCE_VESSEL_EMP_SHOCKWAVE: "Spell. Depletes all energy and shields of all units in a target area.",
    item_names.SCIENCE_VESSEL_DEFENSIVE_MATRIX: "Spell. Provides a target unit with a defensive barrier that can absorb up to 250 damage.",
    item_names.CYCLONE_TARGETING_OPTICS: "Increases Cyclone Lock On casting range and the range while Locked On.",
    item_names.CYCLONE_RAPID_FIRE_LAUNCHERS: "The first 12 shots of Lock On are fired more quickly.",
    item_names.LIBERATOR_CLOAK: CLOAK_DESCRIPTION_TEMPLATE.format("Liberators"),
    item_names.LIBERATOR_LASER_TARGETING_SYSTEM: LASER_TARGETING_SYSTEMS_DESCRIPTION,
    item_names.LIBERATOR_OPTIMIZED_LOGISTICS: "Increases Liberator training speed.",
    item_names.WIDOW_MINE_BLACK_MARKET_LAUNCHERS: "Increases Widow Mine Sentinel Missile range.",
    item_names.WIDOW_MINE_EXECUTIONER_MISSILES: inspect.cleandoc("""
        Reduces Sentinel Missile cooldown.
        When killed, Widow Mines will launch several missiles at random enemy targets.
    """),
    item_names.VALKYRIE_ENHANCED_CLUSTER_LAUNCHERS: "Valkyries fire 2 additional rockets each volley.",
    item_names.VALKYRIE_SHAPED_HULL: "Increases Valkyrie life by 50.",
    item_names.VALKYRIE_FLECHETTE_MISSILES: "Equips Valkyries with Air-to-Surface missiles to attack ground units.",
    item_names.VALKYRIE_AFTERBURNERS: "Ability. Temporarily increases the Valkyries's movement speed by 70%.",
    item_names.CYCLONE_INTERNAL_TECH_MODULE: INTERNAL_TECH_MODULE_DESCRIPTION_TEMPLATE.format("Cyclones", "Factory"),
    item_names.LIBERATOR_SMART_SERVOS: SMART_SERVOS_DESCRIPTION,
    item_names.LIBERATOR_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.LIBERATOR),
    item_names.HERCULES_INTERNAL_FUSION_MODULE: "Hercules can be trained from a Starport without having a Fusion Core.",
    item_names.HERCULES_TACTICAL_JUMP: "Allows Hercules to warp to a target location anywhere on the map.",
    item_names.PLANETARY_FORTRESS_PROGRESSIVE_AUGMENTED_THRUSTERS: inspect.cleandoc("""
        Level 1: Lift Off - Planetary Fortress can lift off.
        Level 2: Armament Stabilizers - Planetary Fortress can attack while lifted off.
    """),
    item_names.PLANETARY_FORTRESS_IBIKS_TRACKING_SCANNERS: "Planetary Fortress can attack air units.",
    item_names.VALKYRIE_LAUNCHING_VECTOR_COMPENSATOR: "Allows Valkyries to shoot air while moving.",
    item_names.VALKYRIE_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.VALKYRIE),
    item_names.PREDATOR_VESPENE_SYNTHESIS: "Gives 1 free Vespene per target hit with Lightning Field.",
    item_names.PREDATOR_ADAPTIVE_DEFENSES: "Predators gain a shield that halves incoming ranged and splash damage while active.",
    item_names.BATTLECRUISER_BEHEMOTH_PLATING: "Increases Battlecruiser armor by 2.",
    item_names.BATTLECRUISER_MOIRAI_IMPULSE_DRIVE: "Increases Battlecruiser movement speed.",
    item_names.PLANETARY_FORTRESS_ORBITAL_MODULE: "Allows Planetary Fortresses to use Scanner Sweep, MULE, and Extra Supplies if those abilities are owned.",
    item_names.DEVASTATOR_TURRET_CONCUSSIVE_GRENADES: "Devastator Turrets slow enemies they hit. Does not stack with Marauder Concussive Shells.",
    item_names.DEVASTATOR_TURRET_ANTI_ARMOR_MUNITIONS: "Increases Devastator Turret damage to armored targets by 10.",
    item_names.DEVASTATOR_TURRET_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.DEVASTATOR_TURRET),
    item_names.MISSILE_TURRET_RESOURCE_EFFICENCY: _get_resource_efficiency_desc(item_names.MISSILE_TURRET),
    item_names.SENSOR_TOWER_ASSISTIVE_TARGETING: "Sensor Towers increase the attack range of defensive buildings in their direct sight range.",
    item_names.SENSOR_TOWER_MULTISPECTRUM_DOPPLER: "Sensor Towers gain +10 sight range and +5 radar range.",
    item_names.SCIENCE_VESSEL_TACTICAL_JUMP: "Allows Science Vessels to warp to a target location anywhere on the map.",
    item_names.LIBERATOR_UED_MISSILE_TECHNOLOGY: "Increases Liberator attack range in Fighter mode by 4.",
    item_names.VIKING_DYNAMIC_AERIAL_SYSTEMS: "Vikings gain 33% movement speed in Fighter Mode and +2 armor in Assault Mode.",
    item_names.MEDIVAC_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.MEDIVAC),
    item_names.EMPERORS_SHADOW_SOVEREIGN_TACTICAL_MISSILES: "Tactical Missile Strikes no longer need to be channeled.",
    item_names.EMPERORS_SHADOW_PSYCHIC_ENHANCERS: "Reduces the energy cost and cooldown of EMP Blast and Pyrokinetic Immolation.",
    item_names.EMPERORS_SHADOW_KARESHI_PHASING_SUIT: "Labyrinth Cloak increases movement speed and lets Emperor's Shadows phase through units.",
    item_names.EMPERORS_SHADOW_NEMESIS_ROUNDS: "EMP Blast and Pyrokinetic Immolation briefly boost Emperor's Shadow weapon damage.",
    item_names.EMPERORS_SHADOW_PROMOTION_GRANTED: "Allows Emperor's Shadows to obtain Rank 3 for additional stats and bonuses. Must be turned on per unit.",
    item_names.SON_OF_KORHAL_THE_PRODIGAL_SON: "Rank 2 Sons of Korhal gain extra range.",
    item_names.SON_OF_KORHAL_SHIELD_OF_THE_DOMINION: "Sons of Korhal gain 25 life.",
    item_names.SON_OF_KORHAL_THE_GOOD_STUFF: "Son of Korhal Stimpack no longer costs health to use, and heals for 20 health instead.",
    item_names.SON_OF_KORHAL_REGAL_WEAPONRY: "Son of Korhal weapons deal +2 damage and gain an additional +1 damage per rank.",
    item_names.SON_OF_KORHAL_PROMOTION_GRANTED: "Allows Sons of Korhal to obtain Rank 3 for additional stats and bonuses. Must be turned on per unit.",
    item_names.FIELD_RESPONSE_THETA_ROYAL_ACADEMY_DEGREE: "Field Response Thetas start at Rank 1.",
    item_names.FIELD_RESPONSE_THETA_HOSPICE_CARE: "Defensive Matrix restores life to affected units.",
    item_names.FIELD_RESPONSE_THETA_PHYSICAL_THERAPY: "Field Response Thetas grant armor to healed units and gain damage reduction while healing.",
    item_names.FIELD_RESPONSE_THETA_OPTICAL_RESTORATION: "Allows Field Response Thetas to cleanse nearby allies and temporarily boost their own vision.",
    item_names.FIELD_RESPONSE_THETA_PROMOTION_GRANTED: "Allows Field Response Thetas to obtain Rank 3 for additional stats and bonuses. Must be turned on per unit.",
    item_names.AEGIS_GUARD_INCAPACITATOR_SHELLS: "Aegis Guard attacks slow enemy units.",
    item_names.AEGIS_GUARD_ADDICTIVE_SUPPLEMENTS: "Aegis Guards gain limited early uses of High-Grade Stimpacks when reaching Ranks 1 and 2.",
    item_names.AEGIS_GUARD_BOLSTERED_BARRIER: "Aegis Guards' Aegis Barrier prevents 50 more damage and recharges 10 seconds faster.",
    item_names.AEGIS_GUARD_SOVEREIGN_NEOSTEEL: "Aegis Guards gain 60 life and an additional 15 life per rank.",
    item_names.AEGIS_GUARD_PROMOTION_GRANTED: "Allows Aegis Guards to obtain Rank 3 for additional stats and bonuses. Must be turned on per unit.",
    item_names.SHOCK_DIVISION_SMART_SERVOS: "Shock Divisions transform between Tank Mode and Siege Mode 3 times as fast.",
    item_names.SHOCK_DIVISION_NAPALM_STRIKE: "Shock Divisions in Siege Mode ignite the ground with their attacks, with size based on splash radius.",
    item_names.SHOCK_DIVISION_RETROFITTED_CANNONS: "Shock Divisions in Tank Mode deal splash damage with their attacks,\nand the Tank Mode weapon benefits from Siege Mode Rank bonus effects.",
    item_names.SHOCK_DIVISION_ARMAMENT_STABILIZERS: "Allows a Shock Division in Siege Mode to attack air units while loaded in a Medivac.",
    item_names.SHOCK_DIVISION_PROMOTION_GRANTED: "Allows Shock Divisions to obtain Rank 3 for additional stats and bonuses. Must be turned on per unit.",
    item_names.BULWARK_COMPANY_MOEBIUS_SHIELDING: "Grants the Bulwark Company 60 shields. Shield regeneration increases each Rank.",
    item_names.BULWARK_COMPANY_ARES_CLASS_TARGETING_ADDON: "At Rank 2, increases the Bulwark Company's anti-air attack range by 2\nand ground attack range by 1.",
    item_names.BULWARK_COMPANY_JUMP_JETS_MKII: "Allows the Bulwark Company to jump up and down cliffs. Increases the range of its Jump Jets ability by 33%.",
    item_names.BULWARK_COMPANY_ANTI_AIR_COUNTERMEASURES: "Reduces damage taken by Bulwark Companies from air units by 3, excluding spell damage.",
    item_names.BULWARK_COMPANY_PROMOTION_GRANTED: "Allows Bulwark Companies to obtain Rank 3 for additional stats and bonuses. Must be turned on per unit.",
    item_names.BLACKHAMMER_HAMMER_OF_THE_LAW: "Reduces the windup of Thor's Hammer and causes it to deal splash damage in a small area around its target.",
    item_names.BLACKHAMMER_INFERNO_BLITZ: "Attacks in Overwatch Mode grant ramping attack speed.",
    item_names.BLACKHAMMER_SMART_SERVOS: "Blackhammers transform between Walker Mode and Overwatch Mode 3 times as fast.",
    item_names.BLACKHAMMER_BULWARK_FIELD: "Blackhammers grant armor to nearby friendly ground units, with a larger bonus in Overwatch Mode.",
    item_names.BLACKHAMMER_PROMOTION_GRANTED: "Allows Blackhammers to obtain Rank 3 for additional stats and bonuses. Must be turned on per unit.",
    item_names.DOMINION_TROOPER_B2_HIGH_CAL_LMG: "Equipping the B-2 High-Cal LMG increases life by 10 and damage by an additional 2.",
    item_names.DOMINION_TROOPER_HAILSTORM_LAUNCHER: "Allows the Troopers to arm with a more powerful weapon, especially effective against armored air units.",
    item_names.DOMINION_TROOPER_CPO7_SALAMANDER_FLAMETHROWER: "Allows the Troopers to arm with a more powerful weapon, especially effective against light ground units.",
    item_names.DOMINION_TROOPER_ADVANCED_ALLOYS: "Trooper weapons cost 20 fewer gas and now last for 5 minutes when dropped on death.",
    item_names.DOMINION_TROOPER_OPTIMIZED_LOGISTICS: "Increases Dominion Trooper training speed.",
    item_names.NIGHT_WOLF_SHOCKWAVE_ARTILLERY: "Night Wolf attacks do splash damage in a line, with length scaling by Rank.",
    item_names.NIGHT_WOLF_PREYSEEKER_MISSILES: "Increases Night Wolf weapon and Apocalypse Now! range, and increases missile speed.",
    item_names.NIGHT_WOLF_ENERGIZED_BACKLASH: "Night Wolves restore energy whenever they fire a missile.",
    item_names.NIGHT_WOLF_ELUSIVE_ROTORS: "Night Wolves take reduced damage while moving.",
    item_names.NIGHT_WOLF_PROMOTION_GRANTED: "Allows Night Wolves to obtain Rank 3 for additional stats and bonuses. Must be turned on per unit.",
    item_names.SKY_FURY_PROMOTION_GRANTED: "Allows Sky Furies to obtain Rank 3 for additional stats and bonuses. Must be turned on per unit.",
    item_names.SKY_FURY_GIANTSLAYER_ROUNDS: "Sky Furies deal an additional 12 damage to Massive targets at Rank 1.",
    item_names.SKY_FURY_AESIR_TURBINES: "Increases Sky Fury movement speed in Fighter Mode.",
    item_names.SKY_FURY_SMART_SERVOS: "Sky Furies transform between Fighter Mode and Assault Mode 3 times as fast.",
    item_names.SKY_FURY_TACTICAL_SUPERIORITY: "Reduces Tactical Realignment's cooldown to 8 seconds and increases its duration from 5 to 8 seconds.",
    item_names.WINGED_NIGHTMARE_PROMOTION_GRANTED: "Allows Winged Nightmares to obtain Rank 3 for additional stats and bonuses. Must be turned on per unit.",
    item_names.WINGED_NIGHTMARE_TOXIC_TYRANT: "Toxic Canister can store up to 2 charges, with a 2-second cooldown between uses.",
    item_names.WINGED_NIGHTMARE_MADDENING_PATHOGEN: "Toxic Canister causes enemies to attack their allies for 2 seconds instead of fleeing. Massive and Heroic units are immune.",
    item_names.WINGED_NIGHTMARE_HORRIFYING_BLAST: "Decloaking damages nearby enemies and causes them to flee. Massive and Heroic units are immune to fear.",
    item_names.WINGED_NIGHTMARE_ADVANCED_LASER_TECHNOLOGY: "Winged Nightmares gain stronger Burst Lasers that hit both ground and air targets and replace Gemini Missiles.",
    item_names.CRIMSON_SERAPH_PROMOTION_GRANTED: "Allows Crimson Seraphs to obtain Rank 3 for additional stats and bonuses. Must be turned on per unit.",
    item_names.CRIMSON_SERAPH_SMART_SERVOS: "Crimson Seraphs transform between Fighter Mode and Defender Mode 3 times as fast.",
    item_names.CRIMSON_SERAPH_RAID_ARTILLERY: "Allows Crimson Seraphs to attack structures in Defender Mode.",
    item_names.CRIMSON_SERAPH_RICOCHET_AMMUNITION: "Killing a target in Defender Mode ricochets the shot to one nearby enemy for 33% damage.",
    item_names.CRIMSON_SERAPH_THERMITE_MISSILES: "Fighter Mode missiles deal 3 more damage to Light targets and have a 25% larger splash radius.",
    item_names.PRIDE_OF_AUGUSTGRAD_PROMOTION_GRANTED: "Allows Prides of Augustgrad to obtain Rank 3 for additional stats and bonuses. Must be turned on per unit.",
    item_names.PRIDE_OF_AUGUSTGRAD_TACTICAL_JUMP: "Allows the Pride of Augustgrad to warp to a target location anywhere on the map.",
    item_names.PRIDE_OF_AUGUSTGRAD_PLASMA_RECYCLING: "Each laser hit against an enemy reduces Yamato Cannon's remaining cooldown by 0.15 seconds.",
    item_names.PRIDE_OF_AUGUSTGRAD_TACTICAL_MISSILE_ARRAY: "Allows the Pride of Augustgrad to launch a Tactical Missile Strike without channeling.",
    item_names.PRIDE_OF_AUGUSTGRAD_FIELD_ASSIST_TARGETING_SYSTEM: "Increases the weapon range of nearby friendly ranged ground units by 1.",
    item_names.ROYAL_GUARD_PRINCIPAL_PROLETARIAT: "Royal Guards gain 10% more experience from all sources.",
    item_names.ROYAL_GUARD_MASS_COLONIZATION: "The first Elite Barracks, Elite Factory, and Elite Starport built in each mission cost no resources and build twice as fast.",
    item_names.ROYAL_INDOCTRINATOR: "Allows Elite Barracks, Elite Factories, and Elite Starports to build the Royal Indoctrinator add-on. Royal Guards trained from an attached Indoctrinator gain additional starting experience.",
    item_names.ROYAL_MEDBOT_FIRST_CLASS_HEALTHCARE: "Reduces Royal Medbot cost by 50 minerals and 50 gas. Royal Medbots heal without using energy.",
    item_names.BUNKER: "Defensive structure. Able to load infantry units, giving them +1 range to their attacks.",
    item_names.MISSILE_TURRET: "Anti-air defensive structure.",
    item_names.SENSOR_TOWER: "Reveals locations of enemy units at long range.",
    item_names.WAR_PIGS: "Mercenary Marines.",
    item_names.DEVIL_DOGS: "Mercenary Firebats.",
    item_names.HAMMER_SECURITIES: "Mercenary Marauders.",
    item_names.SPARTAN_COMPANY: "Mercenary Goliaths.",
    item_names.SIEGE_BREAKERS: "Mercenary Siege Tanks.",
    item_names.HELS_ANGELS: "Mercenary Vikings.",
    item_names.DUSK_WINGS: "Mercenary Banshees.",
    item_names.JACKSONS_REVENGE: "Mercenary Battlecruiser.",
    item_names.SKIBIS_ANGELS: "Mercenary Medics.",
    item_names.DEATH_HEADS: "Mercenary Reapers.",
    item_names.PHANTOM_SQUADRON: "Mercenary Wraiths.",
    item_names.MIDNIGHT_RIDERS: "Mercenary Liberators.",
    item_names.BRYNHILDS: "Mercenary Valkyries.",
    item_names.JOTUN: "Mercenary Thor.",
    item_names.ULTRA_CAPACITORS: "Increases attack speed of units by 5% per weapon upgrade.",
    item_names.VANADIUM_PLATING: "Increases the life of units by 5% per armor upgrade.",
    item_names.ORBITAL_DEPOTS: "Supply depots are built instantly.",
    item_names.MICRO_FILTERING: "Refineries produce Vespene gas 25% faster.",
    item_names.AUTOMATED_REFINERY: "Eliminates the need for SCVs in vespene gas production.",
    item_names.COMMAND_CENTER_COMMAND_CENTER_REACTOR: "Command Centers can train two SCVs at once.",
    item_names.RAVEN: "Aerial Caster unit.",
    item_names.SCIENCE_VESSEL: "Aerial Caster unit. Can repair mechanical units.",
    item_names.TECH_REACTOR: "Merges Tech Labs and Reactors into one add on structure to provide both functions.",
    item_names.ORBITAL_STRIKE: "Trained units from Barracks are instantly deployed on rally point.",
    item_names.BUNKER_SHRIKE_TURRET: "Adds an automated turret to Bunkers.",
    item_names.BUNKER_FORTIFIED_BUNKER: "Bunkers have more life.",
    item_names.PLANETARY_FORTRESS: inspect.cleandoc("""
        Allows Command Centers to upgrade into a defensive structure with a turret and additional armor.
        Planetary Fortresses cannot Lift Off, or cast Orbital Command spells.
    """),
    item_names.PERDITION_TURRET: "Automated defensive turret. Burrows down while no enemies are nearby.",
    item_names.PREDATOR: "Anti-infantry specialist that deals area damage with each attack.",
    item_names.HERCULES: "Massive transport ship.",
    item_names.CELLULAR_REACTOR: "All Terran spellcasters get +100 starting and maximum energy.",
    item_names.PROGRESSIVE_REGENERATIVE_BIO_STEEL: inspect.cleandoc("""
        Allows Terran mechanical units to regenerate health while not in combat.
        Each level increases life regeneration speed.
    """),
    item_names.HIVE_MIND_EMULATOR: "Unlocks the Hive Mind Emulator defensive structure.\nAllows it to permanently Mind Control Zerg units.",
    item_names.ARGUS_AMPLIFIER: "Unlocks the Hive Mind Emulator defensive structure.\nAllows it to permanently Mind Control Protoss units.",
    item_names.PSI_INDOCTRINATOR: "Unlocks the Hive Mind Emulator defensive structure.\nAllows it to permanently Mind Control Terran units.",
    item_names.PSI_DISRUPTER: "Unlocks the Psi Disrupter defensive structure.\nAllows it to slow the attack and movement speeds of all nearby Zerg units.",
    item_names.PSI_SCREEN: "Unlocks the Psi Disrupter defensive structure.\nAllows it to slow the attack and movement speeds of all nearby Protoss units.",
    item_names.SONIC_DISRUPTER: "Unlocks the Psi Disrupter defensive structure.\nAllows it to slow the attack and movement speeds of all nearby Terran units.",
    item_names.DEVASTATOR_TURRET: "Defensive structure. Deals increased damage to armored targets. Attacks ground units.",
    item_names.STRUCTURE_ARMOR: "Increases armor of all Terran structures by 2.",
    item_names.HI_SEC_AUTO_TRACKING: "Increases attack range of all Terran structures by 1.",
    item_names.ADVANCED_OPTICS: "Increases attack range of all Terran mechanical units by 1.",
    item_names.ROGUE_FORCES: "Terran Mercenary calldowns are no longer limited by charges.",
    item_names.MECHANICAL_KNOW_HOW: "Increases mechanical unit life by 20%.",
    item_names.MERCENARY_MUNITIONS: "Increases attack speed of all Terran combat units by 15%.",
    item_names.PROGRESSIVE_FAST_DELIVERY: "Level 1: You can request one Mercenary unit immediately at the start of a mission.\nLevel 2: Request up to 3 Mercenary units immediately.",
    item_names.RAPID_REINFORCEMENT: "Reduces cooldowns of all Terran Mercenary calldowns by 60s.",
    item_names.SIGNAL_BEACON: "Terran Mercenary Calldowns are instantly deployed on rally point.",
    item_names.FUSION_CORE_FUSION_REACTOR: "Fusion Cores increase the energy regeneration of nearby units by +1 energy per second.",
    item_names.NUKE_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(DISPLAY_NAME_NUKES),
    item_names.NUKE_OPTIMIZED_LOGISTICS: "Increases Nuclear Missile building speed.",
    item_names.NUKE_FISSION_PROPELLANT: "Nuclear Missiles can be called down faster.",
    item_names.ZEALOT: "Powerful melee warrior. Can use the charge ability.",
    item_names.STALKER: "Ranged attack strider. Can use the Blink ability.",
    item_names.HIGH_TEMPLAR: "Potent psionic master. Can use the Feedback and Psionic Storm abilities. Can merge into an Archon.",
    item_names.DARK_TEMPLAR: "Deadly warrior-assassin. Permanently cloaked. Can use the Shadow Fury ability.",
    item_names.IMMORTAL: "Assault strider. Can use Barrier to absorb damage.",
    item_names.COLOSSUS: "Battle strider with a powerful area attack. Can walk up and down cliffs.\nAttacks set fire to the ground, dealing extra damage to enemies over time.",
    item_names.PHOENIX: "Air superiority starfighter. Can use Graviton Beam and Phasing Armor abilities.",
    item_names.VOID_RAY: "Surgical strike craft. Has the Prismatic Alignment and Prismatic Range abilities.",
    item_names.CARRIER: "Capital ship. Builds and launches Interceptors that attack enemy targets. Repair Drones heal nearby mechanical units.",
    item_names.STARTING_MINERALS: "Increases the starting minerals for all missions.",
    item_names.STARTING_VESPENE: "Increases the starting vespene for all missions.",
    item_names.STARTING_SUPPLY: "Increases the starting supply for all missions.",
    item_names.NOTHING: "Does nothing. Used to remove a location from the game.",
    item_names.MAX_SUPPLY: "Increases the maximum supply cap for all missions.",
    item_names.MINERAL_FIELD_SIZE: "Mineral Fields yield more minerals.",
    item_names.VESPENE_GEYSER_SIZE: "Vespene Geysers yield more vespene gas.",
    item_names.MUTATOR_GHOST_SPAWN: inspect.cleandoc("""
        Mutator

        Creates a Nuclear Silo building for an enemy player.
        The Nuclear Silo periodically spawns Ghost attack waves,
        which will be able to use Nuclear Strikes.
        Ghosts may use additional abilities, based on mutator level.

        Only works in build missions.
    """),
    item_names.MUTATOR_VOID_DUPLICATE: inspect.cleandoc("""
        Mutator

        Increases the size of enemy attack waves.
        Wave units are duplicated as Void Shades.
        +20% wave size per level, +100% wave size max.

        Only works in build missions.
    """),
    item_names.MUTATOR_NYDUS_NETWORK: inspect.cleandoc("""
        Mutator

        Creates a Nydus Network building for an enemy player.
        The Nydus Network periodically spawns Nydus Worms,
        which will unload Zerg units into your base.
        You can kill the Nydus Worms before they emerge
        to prevent them from unloading units.

        Only works in build missions.
    """),
    item_names.MUTATOR_TINY_BUT_MIGHTY: inspect.cleandoc("""
        Enemy Zerglings, Marines, Zealots, Infested Civilians, and their variants gain 25% maximum life.
    """),
    item_names.MUTATOR_RESILIENT_ARMOR: inspect.cleandoc("""
        Enemy Marauders, Firebats, Roaches, Immortals, Aberrations, and their variants
        gain 2 life and shield armor.
    """),
    item_names.MUTATOR_DEBILITATING_WEAPONS: inspect.cleandoc("""
        Weapon hits from enemy Stalkers, Dragoons, Hydralisks, Goliaths, Infested Marines, and their variants
        reduce the target’s attack speed by 33% for 3 seconds.
    """),
    item_names.MUTATOR_TITANS_OF_WAR: inspect.cleandoc("""
        Enemy Thors, Colossi, Ultralisks, Reavers, and their variants
        gain 20% size, maximum life, and attack speed.
    """),
    item_names.MUTATOR_AERIAL_MASTERS: inspect.cleandoc("""
        Enemy Scouts, Phoenixes, Mutalisks, Vikings, Wraiths,
        and their variants dodge every fourth weapon hit.
    """),
    item_names.MUTATOR_EXPLOSIVE_TENDENCIES: inspect.cleandoc("""
        Enemy Siege Tanks have 40% larger splash radii.
        Enemy Banelings, Archons, and their variants have 50% larger splash radii.
    """),
    item_names.MUTATOR_REJUVENATING_AURA: inspect.cleandoc("""
        Enemy Queens, Brood Queens, Medics, Medivacs, and their variants
        restore 1 life every 0.25 seconds to nearby allies.
        Enemy Sentries and their variants restore 1 shield every 0.25 seconds to nearby allies.
        Overlapping auras do not stack.
    """),
    item_names.MUTATOR_ENABLE_CLOAK: inspect.cleandoc("""
        Mutator

        Allows other Mutators to send cloaked units.
        Does nothing by itself.
    """),
    item_names.REDUCED_MAX_SUPPLY: "Trap Item. Decreases the maximum supply cap for all missions.",
    item_names.SHIELD_REGENERATION: "Increases shield regeneration of all own units.",
    item_names.BUILDING_CONSTRUCTION_SPEED: "Increases building construction speed.",
    item_names.UPGRADE_RESEARCH_SPEED: "Increases weapon and armor research speed.",
    item_names.UPGRADE_RESEARCH_COST: "Decreases weapon and armor upgrade research cost.",
    item_names.NOVA_GHOST_VISOR: "Reveals the locations of enemy units in the fog of war around Nova. Can detect cloaked units.",
    item_names.NOVA_RANGEFINDER_OCULUS: "Increases Nova's vision range and non-melee weapon attack range by 2. Also increases range of melee weapons by 1.",
    item_names.NOVA_DOMINATION: "Gives Nova the ability to mind-control a target enemy unit.",
    item_names.NOVA_BLINK: "Gives Nova the ability to teleport a short distance and cloak for 10s.",
    item_names.NOVA_PROGRESSIVE_STEALTH_SUIT_MODULE: inspect.cleandoc("""
        Level 1: Gives Nova the ability to cloak.
        Level 2: Nova is permanently cloaked.
    """),
    item_names.NOVA_ENERGY_SUIT_MODULE: "Increases Nova's maximum energy and energy regeneration rate.",
    item_names.NOVA_ARMORED_SUIT_MODULE: "Increases Nova's health by 100 and armor by 1. Nova also regenerates life quickly out of combat.",
    item_names.NOVA_JUMP_SUIT_MODULE: "Increases Nova's movement speed and allows her to jump up and down cliffs.",
    item_names.NOVA_C20A_CANISTER_RIFLE: "Allows Nova to equip the C20A Canister Rifle, which has a ranged attack and allows Nova to cast Snipe.",
    item_names.NOVA_HELLFIRE_SHOTGUN: "Allows Nova to equip the Hellfire Shotgun, which has a short-range area attack in a cone and allows Nova to cast Penetrating Blast.",
    item_names.NOVA_PLASMA_RIFLE: "Allows Nova to equip the Plasma Rifle, which has a rapidfire ranged attack and allows Nova to cast Plasma Shot.",
    item_names.NOVA_MONOMOLECULAR_BLADE: "Allows Nova to equip the Monomolecular Blade, which has a melee attack and allows Nova to cast Dash Attack.",
    item_names.NOVA_BLAZEFIRE_GUNBLADE: "Allows Nova to equip the Blazefire Gunblade, which has a melee attack and allows Nova to cast Fury of One.",
    item_names.NOVA_STIM_INFUSION: "Gives Nova the ability to heal herself and temporarily increase her movement and attack speeds.",
    item_names.NOVA_PULSE_GRENADES: "Gives Nova the ability to throw a grenade dealing large damage in an area.",
    item_names.NOVA_FLASHBANG_GRENADES: "Gives Nova the ability to throw a grenade to stun enemies and disable detection in a large area.",
    item_names.NOVA_IONIC_FORCE_FIELD: "Gives Nova the ability to shield herself temporarily.",
    item_names.NOVA_HOLO_DECOY: "Gives Nova the ability to summon a decoy unit which enemies will prefer to target and takes reduced damage.",
    item_names.NOVA_NUKE: "Gives Nova the ability to launch tactical nukes built from the Shadow Ops.",
    item_names.ZERGLING: "Fast inexpensive melee attacker. Hatches in pairs from a single larva. Can morph into a Baneling.",
    item_names.SWARM_QUEEN: "Ranged support caster. Can use the Spawn Creep Tumor and Rapid Transfusion abilities.",
    item_names.HIVE_QUEEN: "Base defender and macro utility caster. Can use the Spawn Creep Tumor, Spawn Larvae, and Transfusion abilities. Moves very slowly off creep.",
    item_names.ROACH: "Durable short ranged attacker. Regenerates life quickly when burrowed.",
    item_names.HYDRALISK: "High-damage generalist ranged attacker.",
    item_names.BANELING: "Anti-ground suicide unit. Does damage over a small area on death. Morphed from the Zergling.",
    item_names.ABERRATION: "Durable melee attacker that deals heavy damage and can walk over other units.",
    item_names.MUTALISK: "Fragile flying attacker. Attacks bounce between targets.",
    item_names.SWARM_HOST: "Siege unit that attacks by rooting in place and continually spawning Locusts.",
    item_names.INFESTOR: "Support caster that can move while burrowed. Can use the Fungal Growth, Parasitic Domination, and Consumption abilities.",
    item_names.ULTRALISK: "Massive melee attacker. Has an area-damage cleave attack.",
    item_names.PYGALISK: "Miniature melee attacker.",
    item_names.SPORE_CRAWLER: "Anti-air defensive structure. Detects cloaked units and can uproot.",
    item_names.SPINE_CRAWLER: "Anti-ground defensive structure. Can uproot to reposition itself.",
    item_names.BILE_LAUNCHER: "Long-range anti-ground bombardment structure.",
    item_names.CORRUPTOR: "Anti-air flying attacker specializing in taking down enemy capital ships.",
    item_names.SCOURGE: "Flying anti-air suicide unit. Hatches in pairs from a single larva.",
    item_names.BROOD_QUEEN: "Flying support caster. Can cast the Ocular Symbiote and Spawn Broodlings abilities.",
    item_names.DEFILER: "Support caster. Can use the Dark Swarm, Consume, and Plague abilities.",
    item_names.INFESTED_MARINE: "General-purpose Infested infantry. Has a timed life of 90 seconds.",
    item_names.INFESTED_BUNKER: "Defensive structure. Periodically spawns Infested infantry that fight from inside. Acts as a mobile ground transport while uprooted.",
    item_names.INFESTED_MISSILE_TURRET: "Anti-air defensive structure. Detects cloaked units and can uproot.",
    item_names.INFESTED_SIEGE_TANK: "Siege tank. Can uproot itself to provide mobile tank support.",
    item_names.INFESTED_DIAMONDBACK: "Fast, high-damage attacker. Can attack while moving and can bring flying units to the ground.",
    item_names.BULLFROG: "Grounded transport. Launches itself through the air, dealing damage and unloading cargo on impact.",
    item_names.INFESTED_BANSHEE: "Tactical-strike aircraft. Can cloak and can be upgraded to burrow.",
    item_names.INFESTED_LIBERATOR: "Anti-Air flying attacker. Attacks deal high area-damage.",
    item_names.PROGRESSIVE_ZERG_MELEE_ATTACK: GENERIC_UPGRADE_TEMPLATE.format("damage", ZERG, "melee ground units"),
    item_names.PROGRESSIVE_ZERG_MISSILE_ATTACK: GENERIC_UPGRADE_TEMPLATE.format("damage", ZERG, "ranged ground units"),
    item_names.PROGRESSIVE_ZERG_GROUND_CARAPACE: GENERIC_UPGRADE_TEMPLATE.format("armor", ZERG, "ground units"),
    item_names.PROGRESSIVE_ZERG_FLYER_ATTACK: GENERIC_UPGRADE_TEMPLATE.format("damage", ZERG, "flyers"),
    item_names.PROGRESSIVE_ZERG_FLYER_CARAPACE: GENERIC_UPGRADE_TEMPLATE.format("armor", ZERG, "flyers"),
    item_names.PROGRESSIVE_ZERG_WEAPON_UPGRADE: GENERIC_UPGRADE_TEMPLATE.format("damage", ZERG, "units"),
    item_names.PROGRESSIVE_ZERG_ARMOR_UPGRADE: GENERIC_UPGRADE_TEMPLATE.format("armor", ZERG, "units"),
    item_names.PROGRESSIVE_ZERG_GROUND_UPGRADE: GENERIC_UPGRADE_TEMPLATE.format("damage and armor", ZERG, "ground units"),
    item_names.PROGRESSIVE_ZERG_FLYER_UPGRADE: GENERIC_UPGRADE_TEMPLATE.format("damage and armor", ZERG, "flyers"),
    item_names.PROGRESSIVE_ZERG_WEAPON_ARMOR_UPGRADE: GENERIC_UPGRADE_TEMPLATE.format("damage and armor", ZERG, "units"),
    item_names.ZERGLING_HARDENED_CARAPACE: "Increases Zergling health by +10.",
    item_names.ZERGLING_ADRENAL_OVERLOAD: "Increases Zergling attack speed.",
    item_names.ZERGLING_METABOLIC_BOOST: "Increases Zergling movement speed.",
    item_names.ROACH_HYDRIODIC_BILE: "Roaches deal +8 damage to light targets.",
    item_names.ROACH_ADAPTIVE_PLATING: "Roaches gain +3 armor when their life is below 50%.",
    item_names.ROACH_TUNNELING_CLAWS: "Allows Roaches to move while burrowed.",
    item_names.HYDRALISK_FRENZY: "Allows Hydralisks to use the Frenzy ability, which increases their attack speed by 50%.",
    item_names.HYDRALISK_ANCILLARY_CARAPACE: "Hydralisks gain +20 health.",
    item_names.HYDRALISK_GROOVED_SPINES: "Hydralisks gain +1 range.",
    item_names.SPAWN_BANELINGS: "One Baneling Nest will periodically spawn Banelings.",
    item_names.BANELING_CORROSIVE_ACID: "Increases the damage banelings deal to their primary target. Splash damage remains the same.",
    item_names.BANELING_RUPTURE: "Increases the splash radius of baneling attacks.",
    item_names.BANELING_REGENERATIVE_ACID: "Banelings will heal nearby friendly units when they explode.",
    item_names.MUTALISK_VICIOUS_GLAIVE: "Mutalisks attacks will bounce an additional 3 times.",
    item_names.MUTALISK_RAPID_REGENERATION: "Mutalisks will regenerate quickly when out of combat.",
    item_names.MUTALISK_SUNDERING_GLAIVE: "Mutalisks deal increased damage to their primary target.",
    item_names.SWARM_HOST_BURROW: "Allows Swarm Hosts to burrow instead of root to spawn locusts.",
    item_names.SWARM_HOST_RAPID_INCUBATION: "Swarm Hosts will spawn locusts 20% faster.",
    item_names.SWARM_HOST_PRESSURIZED_GLANDS: "Allows Swarm Host Locusts to attack air targets.",
    item_names.ULTRALISK_BURROW_CHARGE: "Allows Ultralisks to burrow and charge at enemy units, knocking back and stunning units when it emerges.",
    item_names.ULTRALISK_TISSUE_ASSIMILATION: "Ultralisks recover health when they deal damage.",
    item_names.ULTRALISK_MONARCH_BLADES: "Ultralisks gain increased splash damage.",
    item_names.PYGALISK_STIM: _ability_desc("Pygalisks", "Stimpack", f"temporarily increases movement and attack speed at the cost of {STIMPACK_SMALL_COST} health"),
    item_names.PYGALISK_DUCAL_BLADES: "Pygalisks do splash damage.",
    item_names.PYGALISK_COMBAT_CARAPACE: "Increases Pygalisk health by +25.",
    item_names.CORRUPTOR_CAUSTIC_SPRAY: "Allows Corruptors to use the Caustic Spray ability, which deals ramping damage to buildings over time.",
    item_names.CORRUPTOR_CORRUPTION: "Allows Corruptors to use the Corruption ability, which causes a target enemy unit to take increased damage.",
    item_names.SCOURGE_VIRULENT_SPORES: "Scourge will deal splash damage.",
    item_names.SCOURGE_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.SCOURGE),
    item_names.SCOURGE_SWARM_SCOURGE: "An extra Scourge will be built from each egg at no additional cost.",
    item_names.SPAWN_SCOURGE: "One Spire will periodically spawn Scourges.",
    item_names.ZERGLING_SHREDDING_CLAWS: "Zergling attacks will temporarily reduce their target's armor to 0.",
    item_names.ROACH_GLIAL_RECONSTITUTION: "Increases Roach movement speed.",
    item_names.ROACH_ORGANIC_CARAPACE: "Increases Roach health by +25.",
    item_names.HYDRALISK_MUSCULAR_AUGMENTS: "Increases Hydralisk movement speed.",
    item_names.HYDRALISK_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.HYDRALISK),
    item_names.BANELING_CENTRIFUGAL_HOOKS: "Increases the movement speed of Banelings.",
    item_names.BANELING_TUNNELING_JAWS: "Allows Banelings to move while burrowed.",
    item_names.BANELING_RAPID_METAMORPH: "Banelings morph faster and no longer cost vespene gas to morph.",
    item_names.MUTALISK_SEVERING_GLAIVE: "Mutalisk bounce attacks will deal full damage.",
    item_names.MUTALISK_AERODYNAMIC_GLAIVE_SHAPE: "Increases the attack range of Mutalisks by 2.",
    item_names.SWARM_HOST_LOCUST_METABOLIC_BOOST: "Increases Locust movement speed.",
    item_names.SWARM_HOST_ENDURING_LOCUSTS: "Increases the duration of Swarm Hosts' Locusts by 10s.",
    item_names.SWARM_HOST_ORGANIC_CARAPACE: "Increases Swarm Host health by +40.",
    item_names.SWARM_HOST_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.SWARM_HOST),
    item_names.ULTRALISK_ANABOLIC_SYNTHESIS: "Ultralisks gain increased movement speed.",
    item_names.ULTRALISK_CHITINOUS_PLATING: "Ultralisks gain +2 armor.",
    item_names.ULTRALISK_ORGANIC_CARAPACE: "Ultralisks gain +100 life.",
    item_names.ULTRALISK_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.ULTRALISK),
    item_names.DEVOURER_CORROSIVE_SPRAY: "Devourer attacks will now deal area damage.",
    item_names.DEVOURER_GAPING_MAW: "Devourer's attack speed increased by 25%.",
    item_names.DEVOURER_IMPROVED_OSMOSIS: "Devourer's Acid Spores duration increased by 50%.",
    item_names.DEVOURER_PRESCIENT_SPORES: "Allows Devourers to attack ground targets.",
    item_names.GUARDIAN_PROLONGED_DISPERSION: "Guardians gain +3 range.",
    item_names.GUARDIAN_PRIMAL_ADAPTATION: "Allows Guardians to attack air units with a decreased attack damage.",
    item_names.GUARDIAN_SORONAN_ACID: "Guardians deal +10 increased base damage to ground targets.",
    item_names.GUARDIAN_PROPELLANT_SACS: "Guardians gain increased movement speed.",
    item_names.GUARDIAN_EXPLOSIVE_SPORES: "Allows Guardians to launch an explosive spore at ground targets, dealing damage and knocking them back in an area.",
    item_names.GUARDIAN_PRIMORDIAL_FURY: "Guardians gain increasing attack speed as they attack.",
    item_names.IMPALER_ADAPTIVE_TALONS: "Impalers burrow faster.",
    item_names.IMPALER_SECRETION_GLANDS: "Impalers generate creep while standing still or burrowed.",
    item_names.IMPALER_SUNKEN_SPINES: "Impalers deal increased damage.",
    item_names.IMPALER_DISTRIBUTED_ATTACK: "Allows Impalers to distribute their attacks across multiple targets.",
    item_names.IMPALER_TENTACLE_EXTENSIONS: "Allows Piercing Tentacle to hit an additional nearby secondary target for reduced damage.",
    item_names.IMPALER_DEEP_TUNNEL: _ability_desc("Impalers", "Deep Tunnel", "allows them to burrow to any visible location on the map covered in creep"),
    item_names.LURKER_SEISMIC_SPINES: "Lurkers gain +2 range.",
    item_names.LURKER_ADAPTED_SPINES: "Lurkers deal increased damage to non-light targets.",
    item_names.LURKER_PRESSURIZED_RELEASE: "Lurkers gain +1 range, and an additional +2 range while on creep.",
    item_names.LURKER_CARAPACE: "Lurkers gain +100 temporary life for 10 seconds on burrowing and unburrowing.",
    item_names.LURKER_RAPID_MORPH: "Lurkers morph instantly from Hydralisks, and 15 seconds faster from Morphlings.",
    item_names.LURKER_SONAR_GLANDS: "Lurkers gain detection and +4 sight range while burrowed.",
    item_names.RAVAGER_POTENT_BILE: "Ravager Corrosive Bile deals an additional +40 damage to enemies.",
    item_names.RAVAGER_BLOATED_BILE_DUCTS: "Ravager Corrosive Bile hits a much larger area and no longer deals friendly fire.",
    item_names.RAVAGER_DEEP_TUNNEL: _ability_desc("Ravagers", "Deep Tunnel", "allows them to burrow to any visible location on the map on creep."),
    item_names.RAVAGER_DISINTEGRATING_ACID: inspect.cleandoc("""
        Ravagers reduce the armor of enemies they attack by 1, stacking up to 3 times.
        Corrosive Bile applies max stacks instantly.
    """),
    item_names.RAVAGER_AERIAL_CORROSIVE_BILE: "Ravagers can launch a Corrosive Bile directly at the target location, but it can only damage air units.",
    item_names.RAVAGER_BURROWED_BOMBARDMENT: inspect.cleandoc("""
        Ravagers can attack air units with their weapon while burrowed.
        Ravagers can use Corrosive Bile while burrowed.
    """),
    item_names.RAVAGER_BONE_PLATING: "Ravagers gain +35 maximum health and +1 armor.",
    item_names.RAVAGER_WRITHING_ABOMINATION: "Ravagers spawn 2 Roachlings with Corrosive Bile and spawn 4 Roachlings on death.",
    item_names.VIPER_PARASITIC_BOMB: _ability_desc("Vipers", "Parasitic Bomb", "inflicts an area-damaging effect on an enemy air unit"),
    item_names.VIPER_PARALYTIC_BARBS: "Viper Abduct stuns units for an additional 5 seconds.",
    item_names.VIPER_VIRULENT_MICROBES: "All Viper abilities gain +4 range.",
    item_names.BROOD_LORD_POROUS_CARTILAGE: "Brood Lords gain increased movement speed.",
    item_names.BROOD_LORD_BEHEMOTH_STELLARSKIN: "Brood Lords gain +100 life and +1 armor.",
    item_names.BROOD_LORD_SPLITTER_MITOSIS: "Brood Lord attacks spawn twice as many broodlings.",
    item_names.BROOD_LORD_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(DISPLAY_NAME_BROOD_LORD),
    item_names.INFESTOR_INFESTED_TERRAN: _ability_desc("Infestors", "Spawn Infested Terran"),
    item_names.INFESTOR_MICROBIAL_SHROUD: _ability_desc("Infestors", "Microbial Shroud", "reduces incoming damage from air units in an area"),
    item_names.INFESTOR_CONSUME: "Vanilla baseline ability. " + _ability_desc("Infestors", "Consume", "allows infestors to kill a friendly biological unit to replenish energy"),
    item_names.INFESTOR_NEURAL_PARASITE: "Vanilla baseline ability. " + _ability_desc("Infestors", "Mind Control", "allows infestors to mind control an enemy unit"),
    item_names.SPORE_CRAWLER_BIO_BONUS: "Spore Crawler gain +30 bonus damage against biological units.",
    item_names.HIVE_QUEEN_PSIONIC_MITOCHONDRIA: "Hive Queens spawn with +25 energy, gain +50 maximum energy, and regenerate energy faster on creep.",
    item_names.HIVE_QUEEN_STRAIN_INJECTION: _ability_desc("Hive Queens", "Inject Strains", "causes zerg tech structures to spawn units or manifest attacks."),
    item_names.HIVE_QUEEN_SWELLED_TRANSFUSION: "Hive Queen Transfusion heals +25 life immediately, and can be used off creep.",
    item_names.SWARM_QUEEN_DEEP_TUNNEL: _ability_desc("Swarm Queens", "Deep Tunnel", "allows them to burrow to any visible location on the map covered in creep"),
    item_names.SWARM_QUEEN_ORGANIC_CARAPACE: "Swarm Queens gain +25 life.",
    item_names.SWARM_QUEEN_BIO_MECHANICAL_TRANSFUSION: "Swarm Queen Burst Heal heals an additional +10 life and can now target mechanical units.",
    item_names.SWARM_QUEEN_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.SWARM_QUEEN),
    item_names.SWARM_QUEEN_WILD_MUTATION: _ability_desc("Swarm Queens", "Wild Mutation", "grants a target friendly unit +100 life and double attack speed for 10 seconds"),
    item_names.SWARM_QUEEN_HIVE_QUEEN_INCUBATOR_CHAMBER: "Swarm Queens and Hive Queens may now be built two at a time from the Hatchery, Lair, or Hive.",
    item_names.BROOD_QUEEN_FUNGAL_GROWTH: _ability_desc("Brood Queens", "Fungal Growth"),
    item_names.BROOD_QUEEN_ENSNARE: _ability_desc("Brood Queens", "Ensnare"),
    item_names.BROOD_QUEEN_ENHANCED_MITOCHONDRIA: "Brood Queens start with maximum energy and gain increased energy regeneration. Like powerhouses (of the cell).",
    item_names.DEFILER_PATHOGEN_PROJECTORS: "Defilers gain +4 cast range for Dark Swarm and Plague.",
    item_names.DEFILER_TRAPDOOR_ADAPTATION: "Defilers can now use abilities while burrowed.",
    item_names.DEFILER_PREDATORY_CONSUMPTION: "Defilers can now use Consume on any non-heroic biological unit, not just friendly Zerg.",
    item_names.DEFILER_COMORBIDITY: "Plague now stacks up to three times, and depletes energy as well as health.",
    item_names.ABERRATION_MONSTROUS_RESILIENCE: "Aberrations gain +140 life.",
    item_names.ABERRATION_CONSTRUCT_REGENERATION: "Aberrations gain increased life regeneration.",
    item_names.ABERRATION_PROTECTIVE_COVER: "Aberrations grant damage reduction to allied units directly beneath them.",
    item_names.ABERRATION_BANELING_INCUBATION: "Aberrations spawn 2 Banelings upon death.",
    item_names.ABERRATION_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.ABERRATION),
    item_names.ABERRATION_PROGRESSIVE_BANELING_LAUNCH: inspect.cleandoc("""
        Level 1: Allows Aberrations to periodically throw generated Banelings at air targets.
        Level 2: Can store up to 3 Banelings. Can consume Banelings to recharge faster. Thrown Banelings benefit from Baneling upgrades.
    """),
    item_names.CORRUPTOR_MONSTROUS_RESILIENCE: "Corruptors gain +100 life.",
    item_names.CORRUPTOR_CONSTRUCT_REGENERATION: "Corruptors gain increased life regeneration.",
    item_names.CORRUPTOR_SCOURGE_INCUBATION: "Corruptors spawn 2 Scourge upon death (3 with Swarm Scourge).",
    item_names.CORRUPTOR_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.CORRUPTOR),
    item_names.CORRUPTOR_SPOREFALL: "Corruptors attacking air units cause splash damage to enemy ground units below the target.",
    item_names.PRIMAL_IGNITER_CONCENTRATED_FIRE: "Primal Igniters deal +15 damage vs light armor.",
    item_names.PRIMAL_IGNITER_PRIMAL_TENACITY: "Primal Igniters gain +100 health and +1 armor.",
    item_names.INFESTED_SCV_BUILD_CHARGES: "Starting Infested SCV charges increased to 3. Maximum charges increased to 5.",
    item_names.INFESTED_SCV_CAUTERIZER: "Allows Infested SCVs to repair non-mechanical units.",
    item_names.INFESTED_SCV_RESOURCEFUL: "Infested SCV repairs no longer cost resources.",
    item_names.INFESTED_MARINE_PLAGUED_MUNITIONS: "Infested Marines deal an extra 50 damage over 15 seconds to targets they attack.",
    item_names.INFESTED_MARINE_RETINAL_AUGMENTATION: "Infested Marines gain +1 range.",
    item_names.INFESTED_MARINE_ENDURING_STRAIN: "Infested Marines and Infested Troopers last 30 seconds longer.",
    item_names.INFESTED_MARINE_LEG_ENHANCEMENTS: "Infested Marines and Infested Troopers move faster while off-creep.",
    item_names.INFESTED_BUNKER_CALCIFIED_ARMOR: "Infested Bunkers gain +3 armor.",
    item_names.INFESTED_BUNKER_REGENERATIVE_PLATING: "Infested Bunkers gain increased life regeneration while rooted.",
    item_names.INFESTED_BUNKER_ENGORGED_BUNKERS: "Infested Bunkers gain +2 cargo slots. Infested Trooper spawn cooldown is reduced by 20%.",
    item_names.INFESTED_MISSILE_TURRET_BIOELECTRIC_PAYLOAD: "Increases anti-mechanical damage of Infested Missile Turrets by +6 per missile.",
    item_names.INFESTED_MISSILE_TURRET_ACID_SPORE_VENTS: "Infested Missile Turrets gain a secondary weapon that applies Devourer Acid Spores in an area around the target.",
    item_names.TYRANNOZOR_TYRANTS_PROTECTION: "Tyrannozors grant nearby friendly units 1 armor.",
    item_names.TYRANNOZOR_BARRAGE_OF_SPIKES: _ability_desc("Tyrannozors", "Barrage of Spikes", "deals 60 damage to enemy ground units around the Tyrannozor"),
    item_names.TYRANNOZOR_IMPALING_STRIKE: "Tyrannozor melee attacks stun for 1.5 seconds. Each unit can only be stunned every 6 seconds.",
    item_names.TYRANNOZOR_HEALING_ADAPTATION: "Tyrannozors regenerate life quickly when out of combat.",
    item_names.BILE_LAUNCHER_ARTILLERY_DUCTS: "Increases Bile Launcher range by +8.",
    item_names.BILE_LAUNCHER_RAPID_BOMBARMENT: "Bile Launchers attack 40% faster.",
    item_names.NYDUS_WORM_ECHIDNA_WORM_SUBTERRANEAN_SCALES: f"Increases {DISPLAY_NAME_WORMS} maximum health by 250 and armor by 1.",
    item_names.NYDUS_WORM_ECHIDNA_WORM_JORMUNGANDR_STRAIN: f"Removes emerge time for {DISPLAY_NAME_WORMS}, and allows them to be salvaged to return the resources spent on them.",
    item_names.NYDUS_WORM_RAVENOUS_APPETITE: "Allows Nydus Worms to unload and load units nearly instantly.",
    item_names.NYDUS_WORM_ECHIDNA_WORM_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(DISPLAY_NAME_WORMS),
    item_names.ECHIDNA_WORM_OUROBOROS_STRAIN: "Allows Echidna Worms to train a limited assortment of combat units \n(Zerglings, Pygalisks, Roaches, Hydralisks, and Aberrations) at a reduced time and cost.",
    item_names.INFESTED_SIEGE_TANK_PROGRESSIVE_AUTOMATED_MITOSIS:  inspect.cleandoc("""
        Level 1: Infested Siege Tanks generate 1 Volatile Biomass every 30 seconds.
        Level 2: Infested Siege Tanks generate 1 Volatile Biomass every 10 seconds.
    """),
    item_names.INFESTED_SIEGE_TANK_ACIDIC_ENZYMES: "Infested Siege Tanks deal an additional 15 damage to armored units and structures in both modes.",
    item_names.INFESTED_SIEGE_TANK_DEEP_TUNNEL: _ability_desc("Infested Siege Tanks", "Deep Tunnel", "allows them to burrow to any visible location on the map covered in creep"),
    item_names.INFESTED_SIEGE_TANK_SEISMIC_SONAR: "Infested Siege Tank Tentacle weapon gains +1 range. Volatile Burst weapon gains +3 range.",
    item_names.INFESTED_SIEGE_TANK_BALANCED_ROOTS: "Allows Infested Siege Tanks to attack while moving with their Tentacle weapons.",
    item_names.INFESTED_DIAMONDBACK_CAUSTIC_MUCUS: "Infested Diamondbacks leave behind a trail of acid when moving that deals 12 damage per second to enemy units.",
    item_names.INFESTED_DIAMONDBACK_VIOLENT_ENZYMES: "Infested Diamondbacks deal an additional +8 damage.",
    item_names.INFESTED_DIAMONDBACK_CONCENTRATED_SPEW: "Infested Diamondbacks gain +2 weapon range. Fungal Snare gains +2 range.",
    item_names.INFESTED_DIAMONDBACK_PROGRESSIVE_FUNGAL_SNARE:  inspect.cleandoc("""
        Level 1: Infested Diamondbacks gain the Fungal Snare ability, allowing them to temporarily ground flying units.
        Level 2: Infested Diamondback Fungal Snare ability cooldown reduced by 15 seconds.
    """),
    item_names.BULLFROG_WILD_MUTATION: "Bullfrogs grant themselves and their cargo temporary health and an attack speed boost on impact.",
    item_names.BULLFROG_RANGE: "Bullfrog leap gains +4 range, and unload-leap gains +6 range.",
    item_names.BULLFROG_BROODLINGS: "Bullfrogs spawn two broodlings on impact, in addition to unloading their cargo.",
    item_names.BULLFROG_HARD_IMPACT: "Bullfrogs deal more damage and stun longer on impact.",
    item_names.INFESTED_BANSHEE_BRACED_EXOSKELETON: "Infested Banshees gain +100 life.",
    item_names.INFESTED_BANSHEE_RAPID_HIBERNATION: "Allows Infested Banshees to Burrow. Infested Banshees regenerate 20 life and energy per second while burrowed.",
    item_names.INFESTED_BANSHEE_FLESHFUSED_TARGETING_OPTICS: "Infested Banshees gain +2 range while cloaked.",
    item_names.INFESTED_LIBERATOR_CLOUD_DISPERSAL: "Infested Liberators instantly transform into a cloud of microscopic organisms while attacking.\nReduces incoming damage by 85% while active.",
    item_names.INFESTED_LIBERATOR_VIRAL_CONTAMINATION: "Increases the damage Infested Liberators deal to their primary target by 100%.",
    item_names.INFESTED_LIBERATOR_DEFENDER_MODE: "Allows Infested Liberators to deploy into Defender Mode to attack ground units.\nWeapon knocks back the attack target and damages units behind it.",
    item_names.INFESTED_SIEGE_TANK_FRIGHTFUL_FLESHWELDER: _get_resource_efficiency_desc(item_names.INFESTED_SIEGE_TANK),
    item_names.INFESTED_DIAMONDBACK_FRIGHTFUL_FLESHWELDER: _get_resource_efficiency_desc(item_names.INFESTED_DIAMONDBACK),
    item_names.INFESTED_BANSHEE_FRIGHTFUL_FLESHWELDER: _get_resource_efficiency_desc(item_names.INFESTED_BANSHEE),
    item_names.INFESTED_LIBERATOR_FRIGHTFUL_FLESHWELDER: _get_resource_efficiency_desc(item_names.INFESTED_LIBERATOR),
    item_names.ZERG_EXCAVATING_CLAWS: "Increases movement speed of uprooted Zerg structures, especially off creep. Also increases root speed.",
    item_names.HIVE_CLUSTER_MATURATION: "Lairs are replaced with Hives, and Hatcheries can now upgrade directly to Hives at the Lair's original cost.",
    item_names.HYDRALISK_DEN_MATURATION: "Hydralisk Dens are replaced with Greater Hydralisk Dens, and Drones can now build Greater Hydralisk Dens directly.",
    item_names.SPIRE_MATURATION: "Spires are replaced with Greater Spires, and Drones can now build Greater Spires directly.",
    item_names.MACROSCOPIC_RECUPERATION: "Zerg structures regenerate health rapidly while on creep and out of combat.\nDoes not apply to uprooted structures, or structures with the Mechanical tag.",
    item_names.BIOMECHANICAL_STOCKPILING: "Infested Factories and Starports can store 3 additional unit charges.",
    item_names.BROODLING_PACKING: "Zerg buildings release twice as many broodlings on death. Zerg defensive structures release 4 broodlings on death.",
    item_names.SPAWN_SPLITTERLINGS: "Zerg buildings release splitterlings alongside broodlings on death.",
    item_names.UNRESTRICTED_MUTATION: "Zerg Mercenary units are no longer limited by charges.",
    item_names.CELL_DIVISION: "Adds additional units to Zerg Mercenary calldowns.",
    item_names.EVOLUTIONARY_LEAP: "Halves the initial cooldown for all Zerg Mercenaries.",
    item_names.SELF_SUFFICIENT: "Zerg Mercenaries no longer use supply.",
    item_names.ZERGLING_RAPTOR_STRAIN: "Allows Zerglings to jump up and down cliffs and leap onto enemies. Also increases Zergling attack damage by 2.",
    item_names.ZERGLING_SWARMLING_STRAIN: "Zerglings will spawn instantly and with an extra Zergling per egg at no additional cost.",
    item_names.ROACH_VILE_STRAIN: "Roach attacks will slow the movement and attack speed of enemies.",
    item_names.ROACH_CORPSER_STRAIN: "Units killed after being attacked by Roaches will spawn 2 Roachlings.",
    item_names.IMPALER: "Allows Hydralisks to morph into Impalers.",
    item_names.LURKER: "Allows Hydralisks to morph into Lurkers.",
    item_names.BANELING_SPLITTER_STRAIN: "Banelings will split into two smaller Splitterlings on exploding.",
    item_names.BANELING_HUNTER_STRAIN: "Allows Banelings to jump up and down cliffs and leap onto enemies.",
    item_names.BROOD_LORD: "Allows Mutalisks and Corruptors to morph into Brood Lords.",
    item_names.VIPER: "Allows Mutalisks and Corruptors to morph into Vipers.",
    item_names.SWARM_HOST_CARRION_STRAIN: "Swarm Hosts will spawn Flying Locusts.",
    item_names.SWARM_HOST_CREEPER_STRAIN: "Allows Swarm Hosts to teleport to any creep on the map in vision. Swarm Hosts will spread creep around them when rooted or burrowed.",
    item_names.ULTRALISK_NOXIOUS_STRAIN: "Ultralisks will periodically spread poison, damaging nearby biological enemies.",
    item_names.ULTRALISK_TORRASQUE_STRAIN: "Ultralisks will revive after being killed.",
    item_names.KERRIGAN_KINETIC_BLAST: "Kerrigan deals 300 damage to target unit or structure from long range.",
    item_names.KERRIGAN_HEROIC_FORTITUDE: "Kerrigan gains +200 maximum life and double life regeneration rate.",
    item_names.KERRIGAN_LEAPING_STRIKE: "Kerrigan leaps to her target and deals 150 damage.",
    item_names.KERRIGAN_CRUSHING_GRIP: "Kerrigan stuns enemies in a target area for 3 seconds and deals 30 damage over time. Heroic units are not stunned.",
    item_names.KERRIGAN_CHAIN_REACTION: "Kerrigan's attacks deal normal damage to her target then jump to additional nearby enemies.",
    item_names.KERRIGAN_PSIONIC_SHIFT: "Kerrigan dashes through enemies, dealing 50 damage to all enemies in her path.",
    item_names.ZERGLING_RECONSTITUTION: "Killed Zerglings respawn from your primary Hatchery at no cost.",
    item_names.OVERLORD_IMPROVED_OVERLORDS: "Overlords morph instantly and provide 50% more supply.",
    item_names.AUTOMATED_EXTRACTORS: "Extractors automatically harvest Vespene Gas without the need for Drones.",
    item_names.KERRIGAN_WILD_MUTATION: "Kerrigan gives all units in an area +200 max life and double attack speed for 10 seconds.",
    item_names.KERRIGAN_SPAWN_BANELINGS: "Kerrigan spawns six Banelings with timed life.",
    item_names.KERRIGAN_MEND: "Kerrigan heals for 150 life and heals nearby friendly units for 50 life. An additional +50% life is healed over 15 seconds.",
    item_names.TWIN_DRONES: "Drones morph in groups of two at no additional cost and require less supply.",
    item_names.MALIGNANT_CREEP: "Your units and structures gain increased life regeneration and 30% increased attack speed while on creep. Creep Tumors also spread creep faster and farther.",
    item_names.SUBMERGED_TUMORS: "Your creep tumors are undetectable.",
    item_names.VESPENE_EFFICIENCY: "Extractors produce Vespene gas 25% faster.",
    item_names.ZERG_CREEP_STOMACH: "Zerg buildings no longer take damage off-creep. Defensive structures can now root off-creep.",
    item_names.KERRIGAN_INFEST_BROODLINGS: "Enemies damaged by Kerrigan become infested and will spawn Broodlings with timed life if killed quickly.",
    item_names.KERRIGAN_FURY: "Each of Kerrigan's attacks temporarily increase her attack speed by 15%. Can stack up to 75%.",
    item_names.KERRIGAN_ABILITY_EFFICIENCY: "Kerrigan's abilities have their cooldown and energy cost reduced by 20%.",
    item_names.KERRIGAN_APOCALYPSE: "Kerrigan deals 300 damage (+400 vs Structure) to enemies in a large area.",
    item_names.KERRIGAN_SPAWN_LEVIATHAN: "Kerrigan summons a mighty flying Leviathan with timed life. Deals massive damage and has energy-based abilities.",
    item_names.KERRIGAN_DROP_PODS: "Kerrigan drops Primal Zerg forces with timed life to the battlefield.",
    item_names.KERRIGAN_PRIMAL_FORM: "Kerrigan takes on her Primal Zerg form and gains greatly increased energy regeneration.",
    item_names.KERRIGAN_ASSIMILATION_AURA: "Causes all nearby enemies to drop resources when killed.",
    item_names.KERRIGAN_IMMOBILIZATION_WAVE: "Deals 100 damage to enemies around a large area and stuns them for 10 seconds.",
    item_names.KERRIGAN_LEVELS_10: "Gives Kerrigan +10 Levels.",
    item_names.KERRIGAN_LEVELS_9: "Gives Kerrigan +9 Levels.",
    item_names.KERRIGAN_LEVELS_8: "Gives Kerrigan +8 Levels.",
    item_names.KERRIGAN_LEVELS_7: "Gives Kerrigan +7 Levels.",
    item_names.KERRIGAN_LEVELS_6: "Gives Kerrigan +6 Levels.",
    item_names.KERRIGAN_LEVELS_5: "Gives Kerrigan +5 Levels.",
    item_names.KERRIGAN_LEVELS_4: "Gives Kerrigan +4 Levels.",
    item_names.KERRIGAN_LEVELS_3: "Gives Kerrigan +3 Levels.",
    item_names.KERRIGAN_LEVELS_2: "Gives Kerrigan +2 Levels.",
    item_names.KERRIGAN_LEVELS_1: "Gives Kerrigan +1 Level.",
    item_names.KERRIGAN_LEVELS_14: "Gives Kerrigan +14 Levels.",
    item_names.KERRIGAN_LEVELS_35: "Gives Kerrigan +35 Levels.",
    item_names.KERRIGAN_LEVELS_70: "Gives Kerrigan +70 Levels.",
    item_names.INFESTED_MEDICS: "Mercenary infested Medics that may be called in from the Predator Nest.",
    item_names.INFESTED_SIEGE_BREAKERS: "Mercenary infested Siege Breakers that may be called in from the Predator Nest.",
    item_names.INFESTED_DUSK_WINGS: "Mercenary infested Dusk Wings that may be called in from the Predator Nest.",
    item_names.HUNTER_KILLERS: "Elite Hydralisk strain. Summoned at the Predator Nest.",
    item_names.DEVOURING_ONES: "Elite Zergling strain. Summoned at the Predator Nest.",
    item_names.WISE_OLD_TORRASQUE: "Elite Ultralisk strain. Summoned at the Predator Nest.",
    item_names.HUNTERLING: "Elite strain. Can jump up and down cliffs and stun enemies by jumping on them. Summoned at the Predator Nest.",
    item_names.YGGDRASIL: "Elite Overlord strain that has the ability to transport buildings and ground units. Summoned at the Predator Nest.",
    item_names.CAUSTIC_HORRORS: "Elite Roach Strain that has the ability to attack air units. Summoned at the Predator Nest.",
    item_names.OVERLORD_VENTRAL_SACS: "Overlords gain the ability to transport ground units.",
    item_names.OVERLORD_GENERATE_CREEP: "Overlords gain the ability to generate creep while standing still.",
    item_names.OVERLORD_ANTENNAE: "Increases Overlord sight range.",
    item_names.OVERLORD_PNEUMATIZED_CARAPACE: "Increases Overlord movement speed.",
    item_names.OVERSEER: "Allows Overlords to morph into Overseers. Overseers can use the Spawn Creep Tumor and Contaminate abilities.",
    item_names.GUARDIAN: "Long-range anti-ground flyer. Can attack ground units. Morphed from the Mutalisk or Corruptor.",
    item_names.DEVOURER: "Anti-air flyer. Attack inflict Acid Spores. Can attack air units. Morphed from the Mutalisk or Corruptor.",
    item_names.RAVAGER: "Ranged artillery. Can use Corrosive Bile. Can attack ground units. Morphed from the Roach.",
    item_names.PRIMAL_IGNITER: "Assault unit. Has an area-damage attack. Regenerates life quickly when burrowed. Can attack ground units. Morphed by merging two Roaches.",
    item_names.NYDUS_WORM: "Long-range transport network. Nydus Worms and Nydus Networks can load friendly ground units to be unloaded to any other Nydus structure on the map.",
    item_names.ECHIDNA_WORM: "Long-range deployable base. Unable to load and unload units, but can generate Creep and Creep Tumors.\nCan also serve as a dropoff point for resources and can create Drones.",
    item_names.TYRANNOZOR: "Heavy assault beast. Has a ground-area attack, and powerful anti-air attack. Morphed by merging two Ultralisks.",
    item_names.OBSERVER: "Flying spy. Cloak renders the unit invisible to enemies without detection.",
    item_names.CENTURION: "Powerful melee warrior. Has the Shadow Charge and Darkcoil abilities.",
    item_names.SENTINEL: "Powerful melee warrior. Has the Charge and Reconstruction abilities.",
    item_names.SUPPLICANT: "Powerful melee warrior. Has powerful damage-resistant shields.",
    item_names.INSTIGATOR: "Ranged support strider. Can store multiple Blink charges.",
    item_names.SLAYER: "Ranged attack strider. Can use the Phase Blink and Phasing Armor abilities.",
    item_names.SENTRY: "Robotic support unit. Can use the Guardian Shield ability and can restore the shields of nearby Protoss units.",
    item_names.ENERGIZER: "Robotic support unit. Can use the Chrono Beam ability and can become stationary to power nearby structures.",
    item_names.HAVOC: "Robotic support unit. Can use the Target Lock and Force Field abilities and increases the range of nearby Protoss units.",
    item_names.SIGNIFIER: "Potent permanently cloaked psionic master. Can use the Feedback and Crippling Psionic Storm abilities. Can merge into an Archon.",
    item_names.ASCENDANT: "Potent psionic master. Can use the Psionic Orb, Mind Blast, and Sacrifice abilities.",
    item_names.AVENGER: "Deadly warrior-assassin. Permanently cloaked. Recalls to the nearest Dark Shrine upon death.",
    item_names.BLOOD_HUNTER: "Deadly warrior-assassin. Permanently cloaked. Can use the Void Stasis ability.",
    item_names.DRAGOON: "Ranged assault strider. Has enhanced health and damage.",
    item_names.DARK_ARCHON: "Potent psionic master. Can use the Confuse and Mind Control abilities.",
    item_names.ADEPT: "Ranged specialist. Can use the Psionic Transfer ability.",
    item_names.WARP_PRISM: "Flying transport. Can carry units and become stationary to deploy a power field.",
    item_names.ANNIHILATOR: "Assault Strider. Can use the Shadow Cannon ability to damage air and ground units.",
    item_names.STALWART: "Assault strider. Has shields that deflect high-damage attacks.",
    item_names.VANGUARD: "Assault Strider. Deals splash damage around the primary target.",
    item_names.WRATHWALKER: "Battle strider with a powerful single-target attack. Can walk up and down cliffs.",
    item_names.REAVER: "Area damage siege unit. Builds and launches explosive Scarabs for high burst damage.",
    item_names.DISRUPTOR: "Robotic disruption unit. Can use the Purification Nova ability to deal heavy area damage.",
    item_names.MIRAGE: "Air superiority starfighter. Can use Graviton Beam and Phasing Armor abilities.",
    item_names.SKIRMISHER: "Fast skirmish starfighter. Can target ground units.",
    item_names.CORSAIR: "Air superiority starfighter. Can use the Disruption Web ability.",
    item_names.DESTROYER: "Area assault craft. Can use the Destruction Beam ability to attack multiple units at once.",
    item_names.PULSAR: "Support craft. Applies a slow to attack targets.",
    item_names.DAWNBRINGER: "Flying Anti-Surface Assault Ship. Attacks in an area around the target. Attack count increases as it continues firing.",
    item_names.SCOUT: "Versatile high-speed fighter. Has a powerful anti-armored air attack and a weaker anti-ground attack.",
    item_names.OPPRESSOR: "Tal'Darim Scout variant. Has a weaker air attack, but a stronger ground attack. Can use the Vulcan Blaster ability.",
    item_names.CALADRIUS: "Purifier Scout variant. Has no ground attack, but a stronger air attack which can hit multiple targets.\nCan use the Corona Beam ability.",
    item_names.MISTWING: "Nerazim Scout variant. Specialized stealth fighter. Can use the Cloak, Phantom Dash and Pilot (Transport) abilities.",
    item_names.TEMPEST: "Siege artillery craft. Attacks from long range. Can use the Disintegration ability.",
    item_names.MOTHERSHIP_AIUR: "Ultimate Aiur vessel. Can use Battery Overcharge, Revitalize Shields, and Vortex.\nCloaks nearby friendly units. Morphed from an Aiur Mothership Core.",
    item_names.MOTHERSHIP_PURIFIER: "Ultimate Purifier vessel. Can use Enhanced Power Redirection,\nOverload Weapon Systems, and Vortex. Morphed from a Purifier Mothership Core.",
    item_names.MOTHERSHIP_TALDARIM: "Ultimate Tal'darim vessel. Can use Thermal Lance, Vortex, and Blink.",
    item_names.ARBITER: "Army support craft. Has the Stasis Field and Recall abilities. Cloaks nearby units.",
    item_names.ORACLE: "Flying caster. Can use the Revelation and Stasis Ward abilities.",
    item_names.SKYLORD: "Capital ship. Fires a powerful laser that deals damage in a line. Can use Tactical Jump ability.",
    item_names.TRIREME: "Capital ship. Builds and launches Bombers that attack enemy targets.",
    item_names.PROGRESSIVE_PROTOSS_GROUND_WEAPON: GENERIC_UPGRADE_TEMPLATE.format("damage", PROTOSS, "ground units"),
    item_names.PROGRESSIVE_PROTOSS_GROUND_ARMOR: GENERIC_UPGRADE_TEMPLATE.format("armor", PROTOSS, "ground units"),
    item_names.PROGRESSIVE_PROTOSS_SHIELDS: GENERIC_UPGRADE_TEMPLATE.format("shields", PROTOSS, "units"),
    item_names.PROGRESSIVE_PROTOSS_AIR_WEAPON: GENERIC_UPGRADE_TEMPLATE.format("damage", PROTOSS, "starships"),
    item_names.PROGRESSIVE_PROTOSS_AIR_ARMOR: GENERIC_UPGRADE_TEMPLATE.format("armor", PROTOSS, "starships"),
    item_names.PROGRESSIVE_PROTOSS_WEAPON_UPGRADE: GENERIC_UPGRADE_TEMPLATE.format("damage", PROTOSS, "units"),
    item_names.PROGRESSIVE_PROTOSS_ARMOR_UPGRADE: GENERIC_UPGRADE_TEMPLATE.format("armor", PROTOSS, "units"),
    item_names.PROGRESSIVE_PROTOSS_GROUND_UPGRADE: GENERIC_UPGRADE_TEMPLATE.format("damage and armor", PROTOSS, "ground units"),
    item_names.PROGRESSIVE_PROTOSS_AIR_UPGRADE: GENERIC_UPGRADE_TEMPLATE.format("damage and armor", PROTOSS, "starships"),
    item_names.PROGRESSIVE_PROTOSS_WEAPON_ARMOR_UPGRADE: GENERIC_UPGRADE_TEMPLATE.format("damage and armor", PROTOSS, "units"),
    item_names.PHOTON_CANNON: "Protoss defensive structure. Can attack ground and air units.",
    item_names.KHAYDARIN_MONOLITH: "Advanced Protoss defensive structure. Has superior range and damage, but is very expensive and attacks slowly.",
    item_names.SHIELD_BATTERY: "Protoss defensive structure. Restores shields to nearby friendly units and structures.",
    item_names.PSI_SPIRE: "Protoss defensive structure. Casts Psionic Storm on enemies.\nCan attack ground and air units.",
    item_names.LAUNCH_BAY: "Protoss defensive structure. Releases Interceptors to attack enemies.\nCan attack ground and air units.",
    item_names.PROBE_NERAZIM_COATING: "Probes are permanently cloaked.",
    item_names.SUPPLICANT_BLOOD_SHIELD: "Increases the armor value of Supplicant shields.",
    item_names.SUPPLICANT_SOUL_AUGMENTATION: "Increases Supplicant max shields by +25.",
    item_names.SUPPLICANT_ENDLESS_SERVITUDE: "Increases Supplicant shield regeneration rate.",
    item_names.SUPPLICANT_ZENITH_PITCH: "Allows Supplicants to attack air units.",
    item_names.ADEPT_SHOCKWAVE: "When Adepts deal a finishing blow, their projectiles can jump onto 2 additional targets.",
    item_names.ADEPT_RESONATING_GLAIVES: "Increases Adept attack speed.",
    item_names.ADEPT_PHASE_BULWARK: "Increases Adept shield maximum by +50.",
    item_names.STALKER_DISINTEGRATING_PARTICLES: "Increases weapon damage of Stalkers.",
    item_names.STALKER_PARTICLE_REFLECTION: "Attacks fired by Stalkers have a chance to bounce to additional targets for reduced damage.",
    item_names.INSTIGATOR_BLINK_OVERDRIVE: "Instigators gain +2 maximum blink charges and +1 blink range.",
    item_names.INSTIGATOR_RECONSTRUCTION: "Instigators gain the Reconstruction ability, allowing them to be reconstructed on death with a 240 seconds cooldown.\nUsing Blink reduces the cooldown.",
    item_names.DRAGOON_CONCENTRATED_ANTIMATTER: "Dragoons deal increased damage.",
    item_names.DRAGOON_TRILLIC_COMPRESSION_SYSTEM: "Dragoons gain +20 life and their shield regeneration rate is doubled.\nAllows Dragoons to regenerate shields in combat.",
    item_names.DRAGOON_SINGULARITY_CHARGE: "Increases Dragoon range by +2.",
    item_names.DRAGOON_ENHANCED_STRIDER_SERVOS: "Increases Dragoon movement speed.",
    item_names.DRAGOON_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.DRAGOON),
    item_names.SCOUT_COMBAT_SENSOR_ARRAY: "All Scout variants gain increased range against air and ground.",
    item_names.SCOUT_APIAL_SENSORS: "Scouts gain increased sight range. Also grants an active ability which provides detection and further increases sight range for a short time.",
    item_names.SCOUT_GRAVITIC_THRUSTERS: "All Scout variants gain increased movement speed.",
    item_names.SCOUT_ADVANCED_PHOTON_BLASTERS: "Scouts, Oppressors and Mist Wings gain increased damage against ground targets.",
    item_names.SCOUT_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.SCOUT),
    item_names.SCOUT_SUPPLY_EFFICIENCY: _get_resource_efficiency_desc(item_names.SCOUT, op_re_cost_reduction),
    item_names.OPPRESSOR_ACCELERATED_WARP: "Oppressors gain increased training and warp-in speed.",
    item_names.OPPRESSOR_ARMOR_MELTING_BLASTERS: "Oppressor ground weapons gain bonus damage to armored targets. Vulcan Blaster gains bonus damage to structures.",
    item_names.CALADRIUS_EXTRA_MISSILES: "Side Missiles can fire an additional 2 missiles at nearby air targets.",
    item_names.CALADRIUS_STRUCTURE_TARGETING: "Allows Caladrius to hit ground structures with their anti-air missiles.",
    item_names.CALADRIUS_SOLARITE_REACTOR: "If the Caladrius is low on shields, it recovers shields quickly for a short time.",
    item_names.MISTWING_NULL_SHROUD: "Cloak no longer drains energy (but still prevents base energy regeneration).\nThe Mist Wing becomes undetectable for 5 seconds upon cloaking.",
    item_names.MISTWING_PILOT_TRAINING: "Triples the bonuses granted by a pilot.",
    item_names.TEMPEST_TECTONIC_DESTABILIZERS: "Tempests deal increased damage to buildings.",
    item_names.TEMPEST_QUANTIC_REACTOR: "Tempests deal increased damage to massive units.",
    item_names.TEMPEST_GRAVITY_SLING: "Tempests gain +8 range against air targets and +8 cast range.",
    item_names.TEMPEST_INTERPLANETARY_RANGE: "Tempests gain +8 weapon range against all targets.",
    item_names.TEMPEST_DISTRIBUTED_ATTACK: "Allows Tempests to distribute their attacks across multiple targets.",
    item_names.PHOENIX_IONIC_WAVELENGTH_FLUX: "Increases Phoenix weapon damage by +2.",
    item_names.PHOENIX_ANION_PULSE_CRYSTALS: "Increases Phoenix range by +2.",
    item_names.PHOENIX_SHIELD_CAPACITY: "Increases Phoenix shields by 80 and shield armor by 1.",
    item_names.PHOENIX_LEVITATION_BOOSTER: "Allows Graviton Beam to lift massive units and small structures.",
    item_names.PHOENIX_GRAVIMETRIC_DISCHARGE: "Ion Cannon missiles will chain to one nearby target affected by Graviton Beam.",
    item_names.PHOENIX_ACCELERATED_WARP: "Phoenix gain increased training and warp-in speed.",
    item_names.MIRAGE_AFTERIMAGE: "Allows Mirages to create a hallucination when taking damage.",
    item_names.MIRAGE_ETERNAL_DUTY: "Stargates and Fleet Beacons warp in one free Mirage each.\nThese Mirages are limited to 3 per mission and do not use supply.",
    item_names.MIRAGE_OBSERVER_MODULE: "Mirages gain +1 weapon range, +3 sight range and detection.",
    item_names.MIRAGE_PHASE_ALIGNMENT: "Reduces the cooldown of Phasing Armor by 1 second.",
    item_names.SKIRMISHER_BLOODSHARD_COATING: "Increases the Skirmishers life by 80 and armor by 1.",
    item_names.SKIRMISHER_ESSENCE_DRAIN: "Skirmisher attacks restore up to 10 life over 1 second.",
    item_names.SKIRMISHER_TERRAZINE_INJECTORS: _ability_desc("Skirmishers", "Terrazine Injectors", "massively increases attack speed at the cost of losing health over time. Attack speed bonus decays over the duration"),
    item_names.SKIRMISHER_ULTIMATE_SACRIFICE: "Upon death, the Skirmisher crashes into a nearby enemy ground unit,\ndealing damage in a small area.",
    item_names.SKIRMISHER_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.SKIRMISHER),
    item_names.CORSAIR_STEALTH_DRIVE: "Corsairs become permanently cloaked.",
    item_names.CORSAIR_ARGUS_JEWEL: "Corsairs can store 2 charges of disruption web.",
    item_names.CORSAIR_SUSTAINING_DISRUPTION: "Corsair disruption webs last longer.",
    item_names.CORSAIR_NEUTRON_SHIELDS: "Increases corsair maximum shields by +20.",
    item_names.ORACLE_STEALTH_DRIVE: "Oracles become permanently cloaked.",
    item_names.ORACLE_SKYWARD_CHRONOANOMALY: "The Oracle's Stasis Ward can affect air units.",
    item_names.ORACLE_TEMPORAL_ACCELERATION_BEAM: "Oracles no longer need to spend energy to attack.",
    item_names.ORACLE_BOSONIC_CORE: "Increases starting energy by 150 and maximum energy by 50.",
    item_names.ORACLE_SURFACE_STABILIZER: inspect.cleandoc("""
        Allows the Oracle to transform into Ground mode.
        Ground mode grants increased life, shields and weapon range.
        Pulsar Beam does not use energy in Ground mode, and can only target air units.
    """),
    item_names.ARBITER_CHRONOSTATIC_REINFORCEMENT: "Arbiters gain +50 maximum life and +1 armor.",
    item_names.ARBITER_KHAYDARIN_CORE: _get_start_and_max_energy_desc("Arbiters"),
    item_names.ARBITER_SPACETIME_ANCHOR: "Allows Arbiters to use an alternate version of Stasis Field which lasts 50 seconds longer.",
    item_names.ARBITER_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.ARBITER),
    item_names.ARBITER_JUDICATORS_VEIL: "Increases Arbiter Cloaking Field range.",
    item_names.CARRIER_TRIREME_GRAVITON_CATAPULT: "Carriers and Triremes can launch Interceptors and Bombers more quickly.",
    item_names.CARRIER_SKYLORD_TRIREME_HULL_OF_PAST_GLORIES: "Carrier-class ships gain +2 armor.",
    item_names.MOTHERSHIP_TALDARIM_SUMMON_DEATH_FLEET: "Allows Tal'darim Motherships to summon 6 Destroyers with timed life. Costs resources to install.",
    item_names.MOTHERSHIP_PURIFIER_PLANET_CRACKER: "Allows Purifier Motherships to deal massive damage to ALL OTHER UNITS\nin an increasing area after a brief delay. Costs resources to install.",
    item_names.MOTHERSHIP_AIUR_ASTRAL_RESTORATION: "Allows Aiur Motherships to temporarily increase the radius\nof Cloaking Field and heal allies within it. Costs resources to install.",
    item_names.MOTHERSHIP_TALDARIM_BLOOD_FUSED_PARTICLES: "Taldarim Mothership's primary weapon gains massively increased attacked speed,\nbut has reduced attack damage. Costs resources to research.",
    item_names.MOTHERSHIP_TALDARIM_SHADOW_OF_DEATH: "Taldarim Motherships slow the attack and movement speed of nearby enemy ground units. Costs resources to research.",
    item_names.MOTHERSHIP_TALDARIM_SOUL_FORGED_CONDUITS: "Tal'darim Motherships restore shields and life whenever nearby friendly units die. Tal'darim units provide a stronger heal. Costs resources to research.",
    item_names.MOTHERSHIP_PURIFIER_PURIFIED_EMBERS: "Purifier Motherships reduce the armor and deal damage over time to targets they attack. Costs resources to research.",
    item_names.MOTHERSHIP_PURIFIER_CYBROS_SHIELDING: "Purifier Motherships gain damage reduction while using their offensive abilities. Costs resources to research.",
    item_names.MOTHERSHIP_PURIFIER_ENERGIZED_NETWORK: "Purifier Motherships provide attack speed to nearby friendly units,\nincreased for Purifier units. Costs resources to research.",
    item_names.MOTHERSHIP_AIUR_KHALAI_SHIELD_RECHARGERS: "The Aiur Mothership's weapon will restore shields\nto nearby friendly units when it deals damage. Costs resources to research.",
    item_names.MOTHERSHIP_AIUR_FEEDBACK_CONDUCTORS: "Aiur Mothership abilities will cast Feedback on a nearby enemy unit. Costs resources to research.",
    item_names.MOTHERSHIP_AIUR_SYMBOL_OF_UNITY: "Aiur Motherships grant increased energy regeneration to nearby friendly units,\nincreased for Aiur units. Costs resources to research.",
    item_names.MOTHERSHIP_TIME_FIELD_MODULES: "Allows Motherships to create a large field that manipulates the battlefield,\nwith each Mothership having different effects. Costs resources to install.",
    item_names.MOTHERSHIP_WORMHOLE_MODULES: "Allows Aiur Motherships to use Nexus Recall, Purifier Motherships to use Mass Recall,\nand Taldarim Motherships to use Wormhole Transit. Costs resources to install.",
    item_names.MOTHERSHIP_HANGAR_INSTALLATIONS: "Allows Motherships to install a Hangar to house support drones,\nwith each Mothership having different drones. Costs resources to research.",
    item_names.VOID_RAY_DESTROYER_PULSAR_DAWNBRINGER_FLUX_VANES: "Increases movement speed of Void Ray variants.",
    item_names.DAWNBRINGER_ANTI_SURFACE_COUNTERMEASURES: "Dawnbringers take reduced damage from non-spell ground sources.",
    item_names.DAWNBRINGER_ENHANCED_SHIELD_GENERATOR: "Increases Dawnbringer maximum shields by +50.",
    item_names.PULSAR_CHRONOCLYSM: "Pulsar slow effect is also applied in an area around the primary target.",
    item_names.PULSAR_ENTROPIC_REVERSAL: "Pulsars now regenerate life when out of combat.",
    item_names.DESTROYER_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.DESTROYER),
    item_names.WARP_PRISM_GRAVITIC_DRIVE: "Increases the movement speed of Warp Prisms.",
    item_names.WARP_PRISM_PHASE_BLASTER: "Equips Warp Prisms with an auto-attack that can hit ground and air targets.",
    item_names.WARP_PRISM_WAR_CONFIGURATION: "Warp Prisms transform faster and gain increased power radius in Phasing Mode.",
    item_names.OBSERVER_GRAVITIC_BOOSTERS: "Increases Observer movement speed.",
    item_names.OBSERVER_SENSOR_ARRAY: "Increases Observer sight range.",
    item_names.REAVER_SCARAB_DAMAGE: "Reaver Scarabs deal +25 damage.",
    item_names.REAVER_SOLARITE_PAYLOAD: "Reaver Scarabs gain increased splash damage radius.",
    item_names.REAVER_REAVER_CAPACITY: "Reavers can store 10 Scarabs.",
    item_names.REAVER_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.REAVER),
    item_names.REAVER_BARGAIN_BIN_PRICES: _get_resource_efficiency_desc(item_names.REAVER, op_re_cost_reduction),
    item_names.IMMORTAL_ADVANCED_TARGETING: "Immortals can change their weapons into anti-air mode temporarily.",
    item_names.IMMORTAL_WARP_RELOCATE: _ability_desc("Immortals", "Warp Relocate", "allows them to warp to a nearby location"),
    item_names.IMMORTAL_COUNTERMEASURES: "Immortals deal damage to enemy units attacking them, while their Barrier is active.",
    item_names.IMMORTAL_ETERNAL_DUTY: "Up to twice per mission, upon building a Robotics Facility, an Immortal is warped in immediately.\nThese Immortals do not use supply.",
    item_names.IMMORTAL_NANO_REASSEMBLY: "Immortals regenerate life while not in combat.",
    item_names.ANNIHILATOR_SINGULARITY_CHARGE: "Increases Annihilator attack range by +2.",
    item_names.ANNIHILATOR_DISRUPTOR_DISPERSION: "Annihilator Shadow Cannon slows targets in a small area.",
    item_names.ANNIHILATOR_ADVANCED_TARGETING: "Annihilators can change their weapons into anti-air mode temporarily.",
    item_names.ANNIHILATOR_SHADOW_PATH: "Annihilators are cloaked and get additional movespeed while not in combat.",
    item_names.ANNIHILATOR_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.ANNIHILATOR),
    item_names.VANGUARD_AGONY_LAUNCHERS: "Increases Vanguard attack range by +2.",
    item_names.VANGUARD_MATTER_DISPERSION: "Increases Vanguard attack area.",
    item_names.VANGUARD_FLARE: _ability_desc("Vanguards", "Flare", "reveals a target area and detects cloaked units"),
    item_names.VANGUARD_ACCELERATED_WARP: "Vanguards gain increased training and warp-in speed.",
    item_names.VANGUARD_BLOODSHARD_COATING: "Increases Vanguard life by +25 and armor by +1.",
    item_names.STALWART_HIGH_VOLTAGE_CAPACITORS: "Increases Stalwart attack bounce range by +1.",
    item_names.STALWART_REINTEGRATED_FRAMEWORK: "Increases the movement speed of Stalwarts.",
    item_names.STALWART_STABILIZED_ELECTRODES: "Allows Stalwarts to attack while moving, and increases attack range by +1.",
    item_names.STALWART_LATTICED_SHIELDING: "Increases Stalwart max shields by +50.",
    item_names.STALWART_SOLARITE_SCREEN: "Hardened Shields reduce damage to 5.",
    item_names.DISRUPTOR_CLOAKING_MODULE: "Disruptors are permanently cloaked.",
    item_names.DISRUPTOR_PERFECTED_POWER: "Allows Purification Nova to hit air units. Bonus damage to shields is now baseline for enemies.",
    item_names.DISRUPTOR_RESTRAINED_DESTRUCTION: "Purification Nova does 75% reduced damage to friendly units,\nand only deals friendly fire at the center of the nova.",
    item_names.COLOSSUS_PACIFICATION_PROTOCOL: "Increases Colossus attack speed.",
    item_names.COLOSSUS_EXTENDED_THERMAL_LANCE: "Vanilla baseline upgrade. Increases Colossus attack range by +2.",
    item_names.WRATHWALKER_RAPID_POWER_CYCLING: "Reduces the charging time and increases attack speed of the Wrathwalker's Charged Blast.",
    item_names.WRATHWALKER_EYE_OF_WRATH: "Increases Wrathwalker weapon range by +1.",
    item_names.DARK_TEMPLAR_SHROUD_OF_ADUN: "Increases Dark Templar maximum shields by +80.",
    item_names.DARK_TEMPLAR_BLINK: _ability_desc("Dark Templars", "Blink"),
    item_names.DARK_TEMPLAR_RESOURCE_EFFICIENCY: _get_resource_efficiency_desc(item_names.DARK_TEMPLAR),
    item_names.DARK_TEMPLAR_DARK_ARCHON_MELD: "Allows 2 Dark Templar to meld into a Dark Archon.",
    item_names.DARK_TEMPLAR_ARCHON_MERGE: "Allows 2 Dark Templar to merge into a Archon.",
    item_names.AVENGER_SHADOW_GUARD_TRAINING: "Increases Avengers maximum life by +80.",
    item_names.AVENGER_WAY_OF_RETRIBUTION: "Allows Avengers to charge at nearby enemy units with kills.\nAlso grants temporary attack speed.",
    item_names.AVENGER_STRATEGIC_RETREAT: "On Recall, Avengers grant armor and shield armor to nearby allied units.",
    item_names.AVENGER_ACCELERATED_WARP: "Avengers gain increased training and warp-in speed.",
    item_names.BLOOD_HUNTER_FROZEN_IN_AGONY: "Increases the duration of Void Stasis. The target can be attacked towards the end of the duration.\nAlso allows casting Void Stasis on air units.",
    item_names.BLOOD_HUNTER_ESSENCE_DRAIN: "Blood Hunters recover life and shields over time on attacking,\nwhile a nearby enemy is affected by Void Stasis.",
    item_names.BLOOD_HUNTER_ALARAKS_CALL: "The first 5 Blood Hunters in a mission do not cost any vespene gas.",
    item_names.HIGH_TEMPLAR_SIGNIFIER_UNSHACKLED_PSIONIC_STORM: "High Templar and Signifiers deal increased damage with Psi Storm.",
    item_names.HIGH_TEMPLAR_SIGNIFIER_HALLUCINATION: _ability_desc("High Templar and Signifiers", "Hallucination", "creates 2 hallucinated copies of a target unit"),
    item_names.HIGH_TEMPLAR_SIGNIFIER_KHAYDARIN_AMULET: _get_start_and_max_energy_desc("High Templar and Signifiers"),
    item_names.ARCHON_HIGH_ARCHON: "Archons can use High Templar abilities.",
    item_names.ARCHON_TRANSCENDENCE: "Archons can float in the air. Can traverse cliffs and phase through most units. Increases Archon attack range by 1.",
    item_names.ARCHON_POWER_SIPHON: _ability_desc("Archons", "Power Siphon", "deals damage to a target and replenishes shields over 2 seconds"),
    item_names.ARCHON_ERADICATE: "On death, Archons launch towards nearby enemy ground units, dealing damage on impact.",
    item_names.ARCHON_OBLITERATE: "Archon attacks get increased area of effect, and deal their biological bonus damage to all targets.",
    item_names.DARK_ARCHON_FEEDBACK: _ability_desc("Dark Archons", "Feedback", "drains all energy from a target and deals 1 damage per point of energy drained"),
    item_names.DARK_ARCHON_MAELSTROM: _ability_desc("Dark Archons", "Maelstrom", "stuns biological units in an area"),
    item_names.DARK_ARCHON_ARGUS_TALISMAN: _get_start_and_max_energy_desc("Dark Archons"),
    item_names.ASCENDANT_POWER_OVERWHELMING: "Ascendants gain the ability to sacrifice Supplicants for increased shields and spell damage.",
    item_names.ASCENDANT_CHAOTIC_ATTUNEMENT: "Ascendants' Psionic Orbs gain 25% increased travel distance.",
    item_names.ASCENDANT_BLOOD_AMULET: _get_start_and_max_energy_desc("Ascendants"),
    item_names.ASCENDANT_ARCHON_MERGE: "Allows 2 Ascendants to merge into a Archon.",
    item_names.SENTRY_ENERGIZER_HAVOC_CLOAKING_MODULE: "Sentries, Energizers, and Havocs become permanently cloaked.",
    item_names.SENTRY_ENERGIZER_HAVOC_SHIELD_BATTERY_RAPID_RECHARGING: "Sentries, Energizers, and Havocs gain +100% energy regeneration rate.",
    item_names.SENTRY_FORCE_FIELD: _ability_desc("Sentries", "Force Field", "creates a force field that blocks units from walking through"),
    item_names.SENTRY_HALLUCINATION: _ability_desc("Sentries", "Hallucination", "creates hallucinated versions of Protoss units"),
    item_names.ENERGIZER_RECLAMATION: _ability_desc("Energizers", "Reclamation", "temporarily takes control of an enemy mechanical unit. When the ability expires, the enemy unit self-destructs"),
    item_names.ENERGIZER_FORGED_CHASSIS: "Increases Energizer Life by +20.",
    item_names.HAVOC_DETECT_WEAKNESS: "Havocs' Target Lock gives an additional +15% damage bonus.",
    item_names.HAVOC_BLOODSHARD_RESONANCE: "Havocs gain increased range for Squad Sight, Target Lock, and Force Field.",
    item_names.ZEALOT_LEG_ENHANCEMENTS: "Zealots gain increased movement speed.",
    item_names.ZEALOT_SHIELD_CAPACITY: "Zealots gain +30 maximum shields. Additionally, they gain +2 shield armor while using Whirlwind.",
    item_names.ZEALOT_WHIRLWIND: "Zealot War Council ability.\nGives Zealots the whirlwind ability, dealing damage in an area over 3 seconds.",
    item_names.CENTURION_RESOURCE_EFFICIENCY: "Centurion War Council upgrade.\n" + _get_resource_efficiency_desc(
        item_names.CENTURION),
    item_names.CENTURION_VORAZUNS_TEACHINGS: "Cloaks the Centurion for 5 seconds after using Darkcoil.",
    item_names.CENTURION_QUANTUM_DODGE: "Centurions dodge every 4th instance of damage.",
    item_names.SENTINEL_RESOURCE_EFFICIENCY: "Sentinel War Council upgrade.\n" + _get_resource_efficiency_desc(
        item_names.SENTINEL),
    item_names.SENTINEL_COMBAT_RECONSTRUCTION: "Attacking an enemy restores 1 second of Reconstruction cooldown.",
    item_names.SENTINEL_ADANIUM_CASING: "Sentinels gain +20 maximum life and +1 armor.",
    item_names.STALKER_PHASE_REACTOR: "Stalker War Council upgrade.\nStalkers restore 80 shields over 5 seconds after they Blink.",
    item_names.DRAGOON_PHALANX_SUIT: "Dragoon War Council upgrade.\nDragoons gain +1 range, move slightly faster, and can form tighter formations.",
    item_names.INSTIGATOR_MODERNIZED_SERVOS: "Instigator War Council upgrade.\nInstigators move 28% faster.",
    item_names.INSTIGATOR_IHAN_COIL: "Whenever the Instigator uses Blink, it will fire an additional Particle Disruptor shot at enemies in front of it.",
    item_names.ADEPT_DISRUPTIVE_TRANSFER: "Adept War Council upgrade.\nAdept shades apply a debuff to enemies they touch, increasing damage taken by +5.",
    item_names.SLAYER_PHASE_BLINK: inspect.cleandoc("""
        Slayer War Council ability.
        Slayers can now blink. After blinking, the Slayer's next attack within 8 seconds is overcharged.
        Overcharged attacks deal double damage.
    """),
    item_names.SLAYER_NYON_OVERCHARGE: inspect.cleandoc("""
        Slayers gain an overcharged attack every 14 seconds.
        Overcharged attacks deal double damage.
        Additionally causes all overcharged attacks to deal damage in a small area.
    """),
    item_names.SLAYER_PHASE_ALIGNMENT: "Reduces Phasing Armor cooldown by 1 second.",
    item_names.AVENGER_KRYHAS_CLOAK: "Avenger War Council upgrade.\nAvengers are now permanently cloaked.",
    item_names.DARK_TEMPLAR_LESSER_SHADOW_FURY: "Dark Templar War Council ability.\nDark Templar gain two strikes of their Shadow Fury ability.",
    item_names.DARK_TEMPLAR_GREATER_SHADOW_FURY: "Dark Templar War Council ability.\nDark Templar gain three strikes of their Shadow Fury ability.",
    item_names.BLOOD_HUNTER_BRUTAL_EFFICIENCY: "Blood Hunter War Council upgrade.\nBonus damage against Biological applies to all targets.",
    item_names.SENTRY_DOUBLE_SHIELD_RECHARGE: "Sentry War Council upgrade.\nSentries can heal the shields of two targets at once.",
    item_names.ENERGIZER_MOBILE_CHRONO_BEAM: "Energizer War Council upgrade.\nAllows Energizers to use Chrono Beam in Mobile Mode.",
    item_names.HAVOC_ENDURING_SIGHT: "Havoc War Council upgrade.\nHavoc Squad Sight stays up indefinitely and no longer takes energy.",
    item_names.HIGH_TEMPLAR_PLASMA_SURGE: "High Templar War Council upgrade.\nHigh Templar Psionic Storm will heal fiendly protoss shields under it.",
    item_names.SIGNIFIER_FEEDBACK: "Signifier War Council ability.\n" + _ability_desc("Signifiers", "Feedback", "drains all energy from a target and deals 1 damage per point of energy drained"),
    item_names.ASCENDANT_BREATH_OF_CREATION: "Ascendant War Council upgrade.\nAscendant spells cost -25 energy.",
    item_names.DARK_ARCHON_INDOMITABLE_WILL: "Dark Archon War Council upgrade.\nCasting Mind Control will no longer deplete the Dark Archon's shields.",
    item_names.IMMORTAL_IMPROVED_BARRIER: "Immortal War Council upgrade.\nThe Immortal's Barrier ability absorbs an additional +100 damage.",
    item_names.VANGUARD_RAPIDFIRE_CANNON: "Vanguard War Council upgrade.\nVanguards attack 60% faster.",
    item_names.VANGUARD_FUSION_MORTARS: "Vanguard War Council upgrade.\nVanguards deal +7 damage to armored targets per attack.",
    item_names.ANNIHILATOR_TWILIGHT_CHASSIS: "Annihilator War Council upgrade.\nThe Annihilator gains +100 maximum life.",
    item_names.STALWART_ARC_INDUCERS: "Stalwart War Council upgrade.\nStalwarts damage up to 3 additional units when attacking.",
    item_names.COLOSSUS_FIRE_LANCE: "Colossus War Council upgrade.\nColossi set the ground on fire with their attacks, dealing damage to enemies over time.",
    item_names.WRATHWALKER_AERIAL_TRACKING: "Wrathwalker War Council upgrade.\nWrathwalkers can now target air units.",
    item_names.REAVER_KHALAI_REPLICATORS: "Reaver War Council upgrade.\nReaver Scarabs no longer cost minerals.",
    item_names.DISRUPTOR_MOBILITY_PROTOCOLS: "Disruptor War Council upgrade.\nAllows the Disruptor to move while casting Purification Nova. Also allows the Disruptor to Blink.",
    item_names.WARP_PRISM_WARP_REFRACTION: "Warp Prism War Council upgrade.\nWarp Prisms gain +5 pickup range and unload units 10 times faster.",
    item_names.OBSERVER_INDUCE_SCOPOPHOBIA: "Observer War Council ability.\n" + _ability_desc("Observers", "Induce Scopophobia", "reduces the attack and movement speed of an enemy by 20%"),
    item_names.PHOENIX_DOUBLE_GRAVITON_BEAM: "Phoenix War Council upgrade.\nPhoenixes can now use Graviton Beam to lift two targets at once.",
    item_names.CORSAIR_NETWORK_DISRUPTION: "Corsair War Council upgrade.\nTriples the radius of Disruption Web.",
    item_names.MIRAGE_GRAVITON_BEAM: "Mirage War Council ability.\nAllows Mirages to use Graviton Beam.",
    item_names.SKIRMISHER_PEER_CONTEMPT: "Skirmisher War Council upgrade.\nAllows Skirmishers to target air units.",
    item_names.VOID_RAY_PRISMATIC_RANGE: "Void Ray War Council upgrade.\nVoid Rays gain increased range as they charge their beam.",
    item_names.DESTROYER_REFORGED_BLOODSHARD_CORE: "Destroyer War Council upgrade.\nIncreases the Destroyer's bounce attack damage to 3 (+2 vs armored) at all charge levels, and allows the bounces to benefit from protoss air weapon upgrades.",
    item_names.PULSAR_CHRONO_SHEAR: "Pulsar War Council upgrade.\nSlowing structures also applies a defense debuff.",
    item_names.DAWNBRINGER_SOLARITE_LENS: "Dawnbringer War Council upgrade.\nDawnbringers gain +2 range.",
    item_names.CARRIER_REPAIR_DRONES: "Carrier War Council upgrade.\nCarriers gain 2 repair drones which heal nearby mechanical units.",
    item_names.SKYLORD_JUMP: "Skylord War Council ability.\n" + _ability_desc("Skylords", "Jump", "instantly teleports the Skylord a short distance"),
    item_names.TRIREME_BOMBER_MINIATURIZATION: "Trireme War Council upgrade.\nTriremes now carry a maximum of 5 bombers, up from 3.",
    item_names.TEMPEST_DISINTEGRATION: "Tempest War Council ability.\n" + _ability_desc("Tempests", "Disintegration", "deals 500 damage to a target unit or structure over 20 seconds"),
    item_names.SCOUT_EXPEDITIONARY_HULL: "Scout War Council upgrade.\nScouts gain +25 shields, +50 health, +1 shield armor, and reduced shield regeneration delay.",
    item_names.ARBITER_VESSEL_OF_THE_CONCLAVE: "Arbiter War Council upgrade.\nReduces the energy cost of Recall by 50 and Stasis Field by 100.",
    item_names.ORACLE_STASIS_CALIBRATION: "Oracle War Council upgrade.\nEnemies caught by the Oracle's Stasis Ward may now be attacked for the first 5 seconds of stasis.",
    item_names.MOTHERSHIP_TALDARIM_INTEGRATED_POWER: "Tal'darim Mothership War Council upgrade.\nAllows Tal'darim Motherships to move at full speed outside pylon power.",
    item_names.MOTHERSHIP_AIUR_VALOROUS_RESOLVE: "Aiur Mothership War Council upgrade.\nAiur Motherships also grant shield armor to friendly units in it's Cloaking Field.",
    item_names.MOTHERSHIP_PURIFIER_MOBILE_POWER_FIELD: "Purifier Mothership War Council upgrade.\nPurifier Motherships passively project a power source around them.",
    item_names.OPPRESSOR_VULCAN_BOOSTER: "Oppressor War Council ability.\nReduces the cooldown of Vulcan Blaster, and allows attacking immediately on activation.",
    item_names.CALADRIUS_CORONA_BEAM: "Caladrius War Council ability.\n" + _ability_desc("Caladrius", "Corona Beam", "channels a beam that drains up to 100 of the Caladrius' shields\nto deal up to 200 damage over time to a single target"),
    item_names.MISTWING_PHANTOM_DASH: "Mist Wing War Council ability.\n" + _ability_desc("Mist Wings", "Phantom Dash", "dashes forward to cover some distance quickly. Deals damage in a line if the Mist Wing is cloaked"),
    item_names.SUPPLICANT_SACRIFICE: "Supplicant War Council ability.\nAllows Supplicants to sacrifice themselves to save nearby units from death.",

    item_names.ARTANIS_LIGHTNING_DASH: "Artanis dashes to a target location, dealing damage and stunning enemies on arrival.",
    item_names.ARTANIS_PHASE_PRISM: "Artanis stuns a unit, swaps places with them, and then pulls nearby enemies to himself. He then gains temporary shields.",
    item_names.ARTANIS_VALOR_OF_THE_FIRSTBORN: "Artanis gains 20% attack speed and restores shields on attack.",
    item_names.ARTANIS_VOLTAIC_SHOCK: "Artanis deals damage to units in an area and grounds air units.",
    item_names.ARTANIS_ASTRAL_WIND: "Artanis heals himself and nearby friendly units. Cooldown is reduced whenever Artanis attacks enemies.",
    item_names.ARTANIS_SHIELD_OVERLOAD: "Artanis gains +200 maximum shields. When Artanis casts an ability, he restores shields equal to the ability's energy cost.",
    item_names.ARTANIS_RESURGENCE: "When Artanis takes lethal damage, he becomes invulnerable, unleashes a shockwave\nwhich damages and knocks back nearby enemies, then revives at full health.",
    item_names.ARTANIS_PSIONIC_ASSAULT: "Allows Artanis to attack air units. This weapon can be enabled or disabled in Artanis' passive menu.",
    item_names.ARTANIS_FORCE_OF_WILL: "Artanis gains +150 maximum life and +100% shield and life regeneration. When Artanis is at max health, his life regeneration converts into shield regeneration.",
    item_names.ARTANIS_TEMPERED_IN_TWILIGHT: "Artanis gains +4 attack damage and restores +1 energy each time he attacks.",
    item_names.ARTANIS_STRENGTH_IN_UNITY: "Artanis grants bonuses to nearby friendly units based on the Protoss factions around him.",
    item_names.ARTANIS_SUPPRESSION_PULSE: "Artanis deals damage to nearby enemies and reduces their weapon damage.",
    item_names.ARTANIS_EXTERMINATE: "Tal'darim Aspect Active. Artanis charges his target and begins attacking them with increased damage.",
    item_names.ARTANIS_MALASHS_MALEVOLENCE: "Tal'darim Aspect Passive. Artanis' attacks deal an additional damage to nearby enemy units around his target.",
    item_names.ARTANIS_CLEANSING_SMITE: "Purifier Aspect Active. Artanis deals damage to nearby enemies, then damages nearby enemies over time for a few seconds. Partially restores shields equal to damage done.",
    item_names.ARTANIS_CLOLARIONS_CONFIDENCE: "Purifier Aspect Passive. Whenever Artanis takes damage, he deals damage to a nearby enemy. Can only occur once per second.",
    item_names.ARTANIS_SHADOW_SLICE: "Nerazim Aspect Active. Artanis quickly teleports behind an enemy and deals damage to them before teleporting back. This ability's cooldown and cost are partially refunded if it kills the targeted enemy.",
    item_names.ARTANIS_RASZAGALS_RHYTHM: "Nerazim Aspect Passive. When Artanis uses an ability, his next attack deals additional damage,\nrestores energy, and reduces his ability cooldowns.",
    item_names.ARTANIS_BLADE_WALTZ: "Aiur Aspect Active. Artanis dashes forward, dealing damage to all enemies he passes through\nand additional damage to enemies near the end of the dash.",
    item_names.ARTANIS_TASSADARS_TEACHINGS: "Aiur Aspect Passive. When Artanis deals damage, he deals an additional 12 damage.",

    item_names.SOA_CHRONO_SURGE: "The Spear of Adun increases a target structure's unit warp in and research speeds by +1000% for 20 seconds.",
    item_names.SOA_PROGRESSIVE_PROXY_PYLON: inspect.cleandoc("""
        Level 1: The Spear of Adun quickly warps in a Pylon to a target location.
        Level 2: The Spear of Adun warps in a Pylon, 2 melee warriors, and 2 ranged warriors to a target location.
    """),
    item_names.SOA_PYLON_OVERCHARGE: "The Spear of Adun temporarily gives a target Pylon increased shields and a powerful attack.",
    item_names.SOA_ORBITAL_STRIKE: "The Spear of Adun fires 5 laser blasts from orbit.",
    item_names.SOA_TEMPORAL_FIELD: "The Spear of Adun creates 3 temporal fields that freeze enemy units and structures in time.",
    item_names.SOA_SOLAR_LANCE: "The Spear of Adun strafes a target area with 3 laser beams.",
    item_names.SOA_MASS_RECALL: "The Spear of Adun warps all units in a target area back to the primary Nexus and gives them a temporary shield.",
    item_names.SOA_SHIELD_OVERCHARGE: "The Spear of Adun gives all friendly units a shield that absorbs 200 damage. Lasts 20 seconds.",
    item_names.SOA_DEPLOY_FENIX: "The Spear of Adun drops Fenix onto the battlefield. Fenix is a powerful warrior who will fight for 30 seconds.",
    item_names.SOA_PURIFIER_BEAM: "The Spear of Adun fires a wide laser that deals large amounts of damage in a moveable area. Lasts 15 seconds.",
    item_names.SOA_TIME_STOP: "The Spear of Adun freezes all enemy units and structures in time for 20 seconds.",
    item_names.SOA_SOLAR_BOMBARDMENT: "The Spear of Adun fires 200 laser blasts randomly over a wide area.",
    item_names.MATRIX_OVERLOAD: "All friendly units gain 25% movement speed and 15% attack speed within a Pylon's power field and for 15 seconds after leaving it.",
    item_names.QUATRO: "All friendly Protoss units gain the equivalent of their +1 armor, attack, and shield upgrades.",
    item_names.NEXUS_OVERCHARGE: "The Protoss Nexus gains a long-range auto-attack.",
    item_names.ORBITAL_ASSIMILATORS: "Assimilators automatically harvest Vespene Gas without the need for Probes.",
    item_names.WARP_HARMONIZATION: "Robotics Facilities can transform to utilize Warp In technology. Warp In cooldowns are 20% faster than original build times.",
    item_names.WARP_HARMONIZATION_STARGATE: "Stargates can transform to utilize Warp In technology. Warp In cooldowns are 20% faster than original build times.",
    item_names.GUARDIAN_SHELL: "The Spear of Adun passively shields friendly Protoss units before death, making them invulnerable for 5 seconds. Each unit can only be shielded once every 60 seconds.",
    item_names.RECONSTRUCTION_BEAM: "The Spear of Adun will passively heal mechanical units for 5 and non-biological structures for 10 life per second. Up to 3 targets can be repaired at once.",
    item_names.OVERWATCH: "Once per second, the Spear of Adun will last-hit a damaged enemy unit that is below 50 health.",
    item_names.SUPERIOR_WARP_GATES: "Protoss Warp Gates can hold up to 3 charges of unit warp-ins.",
    item_names.ENHANCED_TARGETING: "Protoss defensive structures gain +2 range.",
    item_names.OPTIMIZED_ORDNANCE: "Increases the attack speed of Protoss defensive structures by 25%.",
    item_names.KHALAI_INGENUITY: "Pylons and Protoss defensive structures warp in near-instantly.",
    item_names.PHOTON_CANNON_REPULSOR_SHELL: "Increases Photon Cannon Shields and Shield Regeneration.",
    item_names.PHOTON_CANNON_PHASE_CANNON: "Allows Photon Cannons to transform into a mobile Phase Cannon form, which cannot attack.",
    item_names.AMPLIFIED_ASSIMILATORS: "Assimilators produce Vespene gas 25% faster.",
    item_names.PROGRESSIVE_WARP_RELOCATE: inspect.cleandoc("""
        Level 1: Protoss structures can be moved anywhere within pylon power after a brief delay. Max 3 charges, shared globally.
        Level 2: No longer consumes or requires charges.
    """),
    item_names.PROBE_WARPIN: "You can warp in additional Probes from your Nexus to any visible location within a Pylon's power field.\nHas a 30 second cooldown and can store up to 2 charges.",
    item_names.ELDER_PROBES: "You can warp in a group of 5 Elder Probes, tough builders from the Brood War.\nElder Probes can provide a Power Field and get reconstructed on death.\nCan only be used once per mission.",
    item_names.PYLON_PSI_ENHANCEMENT: "Pylons provide 50% more supply and a larger power field.",
    item_names.NEXUS_KHAYDARIN_CORE: "Each Nexus provides a power field.",
    item_names.NEXUS_CHRONO_EFFICIENCY: "Doubles the effect of Nexus Chrono Boost.",
    item_names.PROTOSS_BUILDING_SHIELDS: "Protoss structures gain +2 shield armor and can regenerate shield in combat.",
    item_names.PRODUCTION_EFFICIENCY: "Reduces the cost of Gateways by 50 minerals.\nReduces the cost of Robotics Facilities and Stargates by 50 vespene.",
    item_names.OPERATIONAL_EFFICIENCY_FLEET_BEACON: "Removes the vespene cost and halves the mineral cost of Fleet Beacons.\nAlso allows building a Fleet Beacon without a Stargate.",
    item_names.OPERATIONAL_EFFICIENCY_ROBOTICS_BAY: "Removes the vespene cost and halves the mineral cost of Robotics Bays.\nAlso allows building a Robotics Bay without a Robotics Facility.",
    item_names.OPERATIONAL_EFFICIENCY_TEMPLAR_ARCHIVE: "Removes the vespene cost and halves the mineral cost of Templar Archives.\nAlso allows building a Templar Archive without a Gateway.",
    item_names.OPERATIONAL_EFFICIENCY_DARK_SHRINE: "Removes the vespene cost and halves the mineral cost of Dark Shrines.\nAlso allows building a Dark Shrine without a Gateway.",
    item_names.KHAYDARIN_MONOLITH_RAPID_POWER_CYCLING: "Reduces the charging time for Khaydarin Monoliths.",
    item_names.KHAYDARIN_MONOLITH_KHAYDARIN_SURGE: "Khaydarin Monolith attacks stun enemy targets, with a maximum uptime.\nCan stun Heroic targets, with a lower maximum uptime.",
    item_names.PSI_SPIRE_POWER_GRID_STABILIZER: "Psi Spires gain increased range and area of effect.",
    item_names.PSI_SPIRE_ELECTROMAGNETIC_DISRUPTION: "Psi Spires reduce damage and speed of enemies.",
    item_names.LAUNCH_BAY_GRAVITON_CATAPULT: "Launch Bays can launch Interceptors more quickly.",
    item_names.LAUNCH_BAY_FOCUSED_LENS: "Launch Bay Interceptor weapons ignore armor.",
}
# Key descriptions
key_descriptions = {
    key: GENERIC_KEY_DESC
    for key in item_tables.key_item_table.keys()
}
item_descriptions.update(key_descriptions)
