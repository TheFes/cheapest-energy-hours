# EXAMPLE: DISCHARGE HOME BATTERY AT TOP 25% PRICES

## PROBLEM DESCRIPTION
You can expand the life of you home battery system by limiting the number of cycles. You may choose to use grid energy when electricity prices are around average, and discharge only when energy prices are above the threshold.

## SOLUTION
Create a binary sensor that turns on when the current electricity price reaches the top 25% threshold. The threshold is calculated with `mode='top'` and `percentile=0.25` over the macro's configured time range. The example then uses that binary sensor to set the charging strategy.

### REQUIRED
* A price sensor with forecast data supported by the macro and the current price as its state
* A home battery or inverter with a `charging_strategy` select that supports `discharge` and `standby`

Replace the example entity IDs and select options with those provided by your electricity-price and battery integrations.

```yaml
# template binary sensor
template:
  - binary_sensor:
      - name: Home battery should discharge
        unique_id: home_battery_should_discharge
        availability: >
          {% from 'cheapest_energy_hours.jinja' import cheapest_energy_hours %}
          {% set threshold = cheapest_energy_hours(
            sensor='sensor.energy_prices',
            mode='top',
            percentile=0.25
          ) %}
          {{ states('sensor.energy_prices') | is_number and threshold | is_number }}
        state: >
          {% from 'cheapest_energy_hours.jinja' import cheapest_energy_hours %}
          {% set threshold = cheapest_energy_hours(
            sensor='sensor.energy_prices',
            mode='top',
            percentile=0.25
          ) %}
          {{ states('sensor.energy_prices') | float >= threshold | float }}

# automation (replace the select entity and options with your battery's controls)
automation:
  - id: home_battery_discharge_at_top_percentile
    alias: Discharge home battery at high prices
    trigger:
      - platform: state
        entity_id: binary_sensor.home_battery_should_discharge
        to:
          - "on"
          - "off"
    action:
      - choose:
          - conditions:
              - condition: state
                entity_id: binary_sensor.home_battery_should_discharge
                state: "on"
            sequence:
              - action: select.select_option
                target:
                  entity_id: select.charging_strategy
                data:
                  option: discharge
          - conditions:
              - condition: state
                entity_id: binary_sensor.home_battery_should_discharge
                state: "off"
            sequence:
              - action: select.select_option
                target:
                  entity_id: select.charging_strategy
                data:
                  option: standby
```

The cutoff is a price threshold: if prices tie at the cutoff, more than 25% of the prices may match. Adjust the macro's `start` and `end` parameters if you want to calculate the threshold over a different time range.

### NAVIGATION
[CONTENTS](0-how-to.md) | [CHARGE THE CAR USING THE LOWEST RATES](./6b-charge_car.md)
