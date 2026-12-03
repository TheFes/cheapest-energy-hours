# EXAMPLE: DISCHARGE HOME BATTERY AT TOP 25% PRICES

## PROBLEM DESCRIPTION
You can expand the life of you home battery system by limiting the number of cycles. You may choose to use grid energy when electricity prices are around average, and discharge only when energy prices are above the threshold.

## SOLUTION
Create a binary sensor that turns on when the current electricity price reaches the highest 25% threshold. The threshold is calculated with `mode='percentile_high'` and `percentile=0.25` over the macro's configured time range. The example then uses that binary sensor to set the charging strategy.

### REQUIRED
* A price sensor with forecast data supported by the macro and the current price as its state
* A home battery or inverter with a `charging_strategy` select that supports `discharge` and `standby`

Replace the example entity IDs and select options with those provided by your electricity-price and battery integrations.

Do not set `price_factor` in this call: the macro applies it to the forecast prices and threshold, while this template compares that threshold directly with the sensor's state.

```yaml
# template binary sensor
template:
  - binary_sensor:
      - name: Home battery should discharge
        unique_id: home_battery_should_discharge
        state: >
          {% from 'cheapest_energy_hours.jinja' import cheapest_energy_hours %}
          {% set threshold = cheapest_energy_hours('sensor.energy_prices', mode='percentile_high', percentile=0.25, value_on_error=none) %}
          {{ threshold is number and states('sensor.energy_prices') | float(0) >= threshold }}

# automation (replace the select entity and options with your battery's controls)
automation:
  - id: home_battery_discharge_at_top_percentile
    alias: Discharge home battery at high prices
    triggers:
      - trigger: state
        entity_id: binary_sensor.home_battery_should_discharge
        to:
          - "on"
          - "off"
    actions:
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
[CONTENTS](./0-how-to.md) | [EXAMPLES](./6-examples.md)
