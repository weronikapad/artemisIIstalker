import math

SEA_LVL_T = 288.17 #K
SEA_LVL_PRE = 101325.0 #Pa
SEA_LVL_DEN = 1.225 #kg/m^3

LAPSE_RATE = 0.0065 #K/m
GAS_CONST_AIR = 287.05 #J/kg*K
GRAVITY_PULL = 9.80665 #m/s^2
RATIO_SPECIFIC_HEAT = 1.4 #dimensionless

TROPOSPHERE_TOP = 11000.0 #m
STRATOSPHERE_BOTTOM = 11000 #m
STRATOSPHERE_TOP = 20000 #m

def get_conditions(altitude_m):
    """
    Given an altitude in metres, return the temperature (K), pressure (Pa), and density (kg/m^3).

    This implements the ISA model, but doesn't account for wether or diffrent than standard atmosphere.

    Modelled zones: 
    0m - 11000m : Troposphere, temp drops 6.5 K per 1000m
    11000m - 20000m : Lower Stratosphere, temp is constant at 216.65K
    20000m - 32000m : Upper Stratosphere, temp increases 1 K per 1000m
    """
    altitude_m = max(0, altitude_m) 
    
    if altitude_m <= TROPOSPHERE_TOP:
        temp = SEA_LVL_T - (LAPSE_RATE * altitude_m)
        exponent = GRAVITY_PULL / (LAPSE_RATE * GAS_CONST_AIR)
        pressure = SEA_LVL_PRE * (temp / SEA_LVL_T) ** exponent
    elif altitude_m <= STRATOSPHERE_TOP:
        temp = 216.65 #K
        tropopause_temp = SEA_LVL_T - (LAPSE_RATE * TROPOSPHERE_TOP)
        tropopause_exponent = GRAVITY_PULL / (LAPSE_RATE * GAS_CONST_AIR)
        pressure_at_11kkm = SEA_LVL_PRE * (tropopause_temp / SEA_LVL_T) ** tropopause_exponent

        alitude_above_tropopause = altitude_m - TROPOSPHERE_TOP
        pressure = pressure_at_11kkm * math.exp(-GRAVITY_PULL * alitude_above_tropopause / (GAS_CONST_AIR * temp))
    else:
        temp = 216.65 + (0.001 * (altitude_m - STRATOSPHERE_TOP))
        pressure_at_20km = get_conditions(STRATOSPHERE_TOP)["pressure"]
        pressure = pressure_at_20km * (216.56 / temp) ** (GRAVITY_PULL / (0.001 * GAS_CONST_AIR))

    density = pressure / (GAS_CONST_AIR * temp)

    return {
        "temperature_Kelvin": temp,
        "temperature_Celsius": temp - 273.15,
        "pressure_pascal": pressure,
        "density_kg_per_m3": density,
    }

def speed_of_sound(altitude_m):
    """
    Return the speed of sound in m/s at a given altitude in metres (a = sqrt(gamma * R * T))
    """
    temp = get_conditions(altitude_m)["temperature_Kelvin"]
    return math.sqrt(RATIO_SPECIFIC_HEAT * GAS_CONST_AIR * temp)
def feet_to_metres(feet):
    return feet * 0.3048
def flight_level_to_metres(flight_level):
    return feet_to_metres(flight_level * 100)

#test

if __name__ == "__main__":
    test_altitudes = [
        ("Sea level",          0),
        ("Denver (1 mile up)", feet_to_metres(5280)),
        ("FL100 (10,000 ft)",  flight_level_to_metres(100)),
        ("FL380 (cruise)",     flight_level_to_metres(380)),
        ("FL600 (U-2 spy)",    flight_level_to_metres(600)),
        ("Stratosphere top",   20000),
    ]
    print(f"\n{'Altitude':<26} {'Temp (°C)':>10} {'Pressure':>12} {'Density':>12} {'Speed of sound':>16}")
    print("─" * 80)

    for label, altitude in test_altitudes:
        conditions = get_conditions(altitude)
        speed = speed_of_sound(altitude)
        print(f"{label:<26} {conditions['temperature_Celsius']:>10.2f} {conditions['pressure_pascal']:>12.2f} {conditions['density_kg_per_m3']:>12.4f} {speed:>16.2f}")

    print()



