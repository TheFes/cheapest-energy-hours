# EXAMPLE: TURN A DEVICE ON AT THE LOWEST PRICE WHILE YOU ARE SLEEPING

In the example below a dishwasher is used, but this can be any appliance.

## PROBLEM DESCRIPTION
Every time before going to bed, the dishwasher is turned on. But it could be that later during the night, the prices are lower. Luckily it is a smart dishwasher which can be turned on remotely, and is integrated in Home Assistant. The program which is always used takes 2.5 hours, and the start time should be after 22:00 when the dishwasher is already closed, or when the door is closed after 22:00. It should be finished at 8:00 in the morning.

## COMPLICATING FACTORS
The start time can be either before or after midnight. With `start='22:00', end='08:00'` the macro places the period over midnight based on the current time, so in the evening it uses 22:00 today until 08:00 tomorrow, and after midnight 22:00 yesterday until 08:00 today. However, after midnight the source data can be different, as some sources no longer have the data of yesterday. If the cheapest block starts at 23:00, a template which updates after midnight could then select a later block, like 4:00 - 6:30, which potentially makes the dishwasher run the program twice.

## BASIC SOLUTION
If the data would not span the night `mode='is_now'` could be used, but that's not possible here because of the factors described above. In this case it's best to use a trigger based template sensor which will trigger before your start time (with some fallbacks in case Home Assistant is down at that moment). You can then turn on the dishwasher when the current time matches that sensor.

### REQUIRED
* A device which can be turned on by Home Assistant
* A sensor indicating it's ready to turn on (door is closed)

```yaml
# template sensor
template:
  - triggers:
      - trigger: time
        at:
          - "19:30"
          - "20:30"
          - "21:30"
    sensor:
      - unique_id: f8853830-bf81-46d4-85a9-379c25c37c23
        name: Dishwasher Start Time
        device_class: timestamp
        state: >
          {%- set sensor = 'sensor.energy_prices' -%}
          {% from 'cheapest_energy_hours.jinja' import cheapest_energy_hours %}
          {{ cheapest_energy_hours(sensor=sensor, hours=2.5, start='22:00', end='08:00') }}

# automation
automation:
  - id: 3f61bd8e-81b8-4d62-8d5d-96d8596e29b1
    alias: Start Dishwasher During Night
    triggers:
      - trigger: time
        at: sensor.dishwasher_start_time
    conditions:
      - condition: state
        entity_id: binary_sensor.dishwasher_door
        state: "off"
    actions:
      - action: switch.turn_on
        target:
          entity_id: switch.start_dishwasher
```

## ADVANCED SOLUTION
If the dishwasher also has a binary sensor indicating that remote start is activated, you can use that as well to make sure you don't miss the trigger if e.g. the lowest price is at 22:00 and you are having a party which ends late. And maybe it also has a binary sensor indicating the door is closed, so it doesn't trigger the automation while the door is still open.
You can use both in the template sensor to make sure it updates the trigger time accordingly. If the door is not closed, or the remote functionality is not active, the template sensor will be `unavailable` so the automation will not trigger then.

### REQUIRED
* A device which can be turned on by Home Assistant
* A sensor indicating it can be started remotely
* A sensor indicating it's ready to turn on (door is closed)

```yaml
# template sensor
template:
  - triggers:
      - trigger: time
        at:
          - "19:30"
          - "20:30"
          - "21:30"
      - trigger: state
        entity_id:
          - binary_sensor.dishwasher_door
          - binary_sensor.dishwasher_remote_active
    sensor:
      - unique_id: f8853830-bf81-46d4-85a9-379c25c37c23
        name: Dishwasher Start Time
        device_class: timestamp
        state: >
          {%- set sensor = 'sensor.energy_prices' -%}
          {% from 'cheapest_energy_hours.jinja' import cheapest_energy_hours %}
          {{ cheapest_energy_hours(sensor=sensor, hours=2.5, start='22:00', end='08:00', look_ahead=true) }}
        availability: "{{ is_state('binary_sensor.dishwasher_door', 'off') and is_state('binary_sensor.dishwasher_remote_active', 'on') }}"

# automation
# the door sensor is covered in the sensor now, no need to check on it in the automation
automation:
  - id: 3f61bd8e-81b8-4d62-8d5d-96d8596e29b1
    alias: Start Dishwasher During Night
    triggers:
      - trigger: time
        at: sensor.dishwasher_start_time
    actions:
      - action: switch.turn_on
        target:
          entity_id: switch.start_dishwasher
```

### NAVIGATION
[CONTENTS](./0-how-to.md) | [CHARGE THE CAR USING THE LOWEST RATES](./6b-charge_car.md)
