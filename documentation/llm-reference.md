# cheapest_energy_hours — reference for AI assistants

This page is a complete, compact reference for language models that write Home Assistant templates with this macro. The other pages in this folder explain the same things for humans in more detail. Everything here is verified by the tests in this repository.

## Summary

`cheapest_energy_hours` is a Jinja macro for Home Assistant (2024.11 or newer), installed as a custom template (file `custom_templates/cheapest_energy_hours.jinja`, usually via the Home Assistant Marketplace, or HACS before 2026.11). It finds the cheapest (or most expensive) block of time in dynamic energy prices, and returns its start time, end time, prices, or whether it is active now. It does not create entities: it is used in template sensors, template binary sensors, automations and scripts.

## Rules for writing templates with this macro

1. Every template that calls the macro must import it first, in the same template:
   `{% from 'cheapest_energy_hours.jinja' import cheapest_energy_hours %}`
2. Pass the price sensor first, or as `sensor=`. Pass **all other parameters as keyword arguments** (`hours=3`), never by position.
3. The macro returns **native types**: a datetime for `start`/`end`/`time_min`/`time_max`, a number for prices and percentile cutoffs, a boolean for `is_now`/`extreme_now`, a list or a dict. Use `device_class: timestamp` for a sensor with a datetime state.
4. On invalid input or missing data it returns a **string** starting with `1 error:` (or `N errors:`). Use `value_on_error` to return something else, e.g. `value_on_error=false` in a binary sensor.
5. By default only today is searched (`00:00` today until `00:00` tomorrow), including the past. Add `include_tomorrow=true` for tomorrow's prices and `look_ahead=true` to skip the past.
6. For a period over midnight, give a time string `start` later than `end` (`start='22:00', end='08:00'`). Do not add `include_tomorrow` for that.
7. When the result must not change during the night, use a trigger-based template sensor which triggers in the evening.
8. `source_settings` values use hyphens (`'entso-e'`, `'amber-electric'`). Underscored values are ignored.
9. Do not use parameters that are not listed below. There is no `duration`, `period`, `entity_id`, `minutes` or `cheapest` parameter, and no `cheapest` mode.

## Signature

```text
cheapest_energy_hours(sensor, hours=1, start='00:00', end='00:00', mode='start', ...) -> datetime | float | bool | list | dict | str
```

All parameters, with their defaults, are in the tables below.

## Parameters

### Source data

| Name | Type | Default | Effect |
|---|---|---|---|
| `sensor` | entity ID | searched | Sensor with the prices in its attributes. If missing, unknown or unavailable, a sensor with `attr_today` and `attr_tomorrow` is searched |
| `price_data` | list of dicts | none | Prices directly, e.g. from an action response. Replaces `sensor` |
| `source_settings` | str | `'default'` | Preset for the 5 settings below, see [source settings](#source-settings) |
| `attr_today` | str | `'raw_today'` | Attribute with today's prices |
| `attr_tomorrow` | str | `'raw_tomorrow'` | Attribute with tomorrow's prices |
| `attr_all` | str | `'prices'` | Attribute with all prices; used instead of today/tomorrow when it has data |
| `time_key` | str | `'start'` | Key of the start time in each price item |
| `value_key` | str | `'value'` | Key of the price in each price item |
| `datetime_in_data` | bool | `true` | `false` when the attributes are plain lists of prices, the first one at midnight today |
| `data_minutes` | int | `60` | Minutes per price when `datetime_in_data=false` |

When `attr_today`, `attr_tomorrow`, `attr_all`, `time_key` or `value_key` don't match the data, the macro tries to find them.

### Data selection

| Name | Type | Default | Effect |
|---|---|---|---|
| `hours` | float or `'all'` | `1` | Length of the block. `'all'`: everything between start and end. With `weight` and no `hours`: length of the weight list |
| `start` | time string, datetime, datetime string, timestamp | `'00:00'` | Start of the period to search. A time string is today (tomorrow with `include_today=false`) |
| `end` | time string, datetime, datetime string, timestamp | `'00:00'` | End of the period. `'00:00'` = next midnight. A time string is tomorrow with `include_tomorrow=true` |
| `include_today` | bool | `true` | `false`: the default or time string `start` is tomorrow |
| `include_tomorrow` | bool | `false` | `true`: the default or time string `end` is tomorrow |
| `look_ahead` | bool | `false` | `true`: start no earlier than now |
| `no_weight_points` | int | price slots per hour | Weight points per hour (`4` = per 15 min, `60` = per minute) |
| `weight` | list of numbers | none | Relative energy use per weight point, to find the cheapest start for a device with a varying use |
| `kwh` | float | none | Energy used in the block, for `estimated_costs` |
| `program` | str | none | Name of a plot in the energy plot sensor; sets `weight`, `no_weight_points` and `kwh` |
| `plot_sensor` | entity ID | `'sensor.energy_plots'` | Energy plot sensor |
| `plot_attr` | str | `'energy_plots'` | Attribute of the energy plot sensor |

`hours`, `start` and `end` are rounded to whole price slots or weight points (`start` down, `hours` and `end` up).

### Output

| Name | Type | Default | Effect |
|---|---|---|---|
| `mode` | str | `'start'` | What to return, see [modes](#modes) |
| `split` | bool | `false` | `true`: the cheapest slots, not one consecutive block. `weight` is not used |
| `min_split_hours` | float | none | Minimum length of each block with `split=true` |
| `lowest` | bool | `true` | `false`: find the most expensive block |
| `latest_possible` | bool | `false` | `true`: the last block when several have the same price |
| `price_tolerance` | float or `'N%'` | `0` | Blocks within this margin of the cheapest block count as cheapest, so the earliest (or with `latest_possible`, the latest) of them is returned. Also used by `extreme_now` |
| `price_factor` | float | `1` | Multiply all prices, e.g. `1.21` for 21% VAT, `0.01` for cents |
| `precision` | int | `5` | Decimals of prices |
| `percentile` | float | `0.2` | Fraction from `0` to `1` used by `percentile_high`, `percentile_low` and `all`; prices tied at the cutoff can make the matching share larger |
| `use_hourly_avg` | bool | `false` | Average prices per hour |
| `time_format` | str | none | `'time24'` (`03:00`), `'time12'` (`03:00 AM`), `'isoformat'`, `'datetime'` or a strftime format. none = datetime objects (isoformat strings in mode `all`) |
| `value_on_error` | anything | none | Returned instead of the error message |
| `debug` | bool | `false` | Return a dict with the output, input and data used |

### Modes

| `mode` | Returns | Meaning |
|---|---|---|
| `start` | datetime | Start of the block (with `split=true`: of the first block) |
| `end` | datetime | End of the block (with `split=true`: of the last block) |
| `min` / `max` | float | Lowest / highest price in the block |
| `time_min` / `time_max` | datetime | Start of the slot with the lowest / highest price |
| `average` | float | Average price |
| `weighted_average` | float | Average price using `weight` |
| `list` | list | Prices in the block |
| `is_now` | bool | Now is inside the block |
| `extreme_now` | bool | The current price is the lowest (highest with `lowest=false`) between start and end, within `price_tolerance` |
| `estimated_costs` | float | Costs of `kwh` in the block; `unknown` without `kwh` |
| `percentile_high` | number | Price cutoff for the highest `percentile` share of prices in the configured time range; ignores `hours` |
| `percentile_low` | number | Price cutoff for the lowest `percentile` share of prices in the configured time range; ignores `hours` |
| `all` | dict | All of the above, plus `datapoints_per_hour`, `hours` and `datapoints` (list of dicts with `split=true`) |
| `split` | list | Same as `split=true, mode='all'`: one dict per block (`start`, `end`, `hours`, `prices`, `is_now`) and a totals dict |

### Source settings

| `source_settings` | Integration | Sets |
|---|---|---|
| `default` / `nordpool` | Nordpool (custom), the energy price sensor blueprint | `raw_today`, `raw_tomorrow`, `prices`, `start`, `value` |
| `amber-electric` | Amber Electric | `attr_all='forecasts', time_key='start_time', value_key='per_kwh'` |
| `entso-e` | ENTSO-E (custom) | `attr_today='prices_today', attr_tomorrow='prices_tomorrow', time_key='time', value_key='price'` |
| `frank-energie` | Frank Energie (custom) | `attr_all='prices', time_key='from', value_key='price'` |
| `ge-spot` / `ge-spot-hourly` | GE-Spot (custom) | `today_interval_prices` / `today_hourly_prices` etc., `time_key='time', value_key='value'` |
| `octopus-energy` | Octopus Energy (custom) | `attr_all='rates', value_key='value_incl_vat'` |
| `zonneplan` | Zonneplan (custom) | `attr_all='forecast', value_key='electricity_price'` |

The core Nordpool, Tibber, EnergyZero and EasyEnergy integrations provide prices with an action. Use the [energy price sensor blueprint](./blueprints/energy_price_sensor.md) to store them in a sensor (no source settings needed), or pass the action response as `price_data`.

## Errors (returned as the output string)

Format: `1 error: <message>` or `2 errors: <message>, <message>`.

| Message | Cause |
|---|---|
| `No valid sensor found` | no `sensor`/`price_data`, and no sensor with `attr_today`/`attr_tomorrow` found |
| `No valid data in <sensor>` | the sensor has no usable price attributes |
| `No valid data in provided price_data` | `price_data` is not a list of dicts |
| `Time key '<key>' not found in data` / `Value key '<key>' not found in data` | wrong `time_key` / `value_key` |
| `Invalid mode '<mode>' selected` | unknown `mode` |
| `Numeric input between 0 and 1 expected for percentile, '<value>' can not be processed as a fraction` | `percentile` is not numeric or outside `0` to `1` in `percentile_high`, `percentile_low` or `all` |
| `Boolean input expected for <parameter>, ...` | non-boolean `include_today`, `include_tomorrow`, `look_ahead`, `lowest` or `latest_possible` |
| `Numeric input or percentage expected for price_tolerance, ...` / `Numeric input expected for kwh, ...` | invalid number |
| `Selected program '<program>' is not available or has no data` | unknown `program` |
| `Selected start parameter is after the end parameter` | `start` after `end` |
| `<x> hours between start and end, where <y> hours are required` | the period is shorter than `hours` |
| `<n> datapoints (<x> hours) in selection, where <m> (<y> hours) are expected` | not enough prices in the period, e.g. tomorrow's prices not published yet |

## Example data

The verified examples below use `sensor.energy_prices` with hourly prices in `raw_today` and `raw_tomorrow` (`{'start': '2024-01-02T00:00:00+01:00', 'value': 0.3}`, ...), time zone Europe/Amsterdam, and now = 2024-01-02 12:00.

| Hour | 00 | 01 | 02 | 03 | 04 | 05 | 06 | 07 | 08 | 09 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| today | 0.30 | 0.28 | 0.25 | 0.22 | 0.20 | 0.18 | 0.21 | 0.27 | 0.33 | 0.31 | 0.26 | 0.20 | 0.15 | 0.12 | 0.14 | 0.19 | 0.25 | 0.34 | 0.38 | 0.36 | 0.31 | 0.27 | 0.24 | 0.22 |
| tomorrow | 0.21 | 0.19 | 0.16 | 0.10 | 0.09 | 0.11 | 0.17 | 0.26 | 0.32 | 0.30 | 0.25 | 0.18 | 0.12 | 0.08 | 0.10 | 0.16 | 0.24 | 0.33 | 0.37 | 0.35 | 0.30 | 0.26 | 0.23 | 0.20 |

## Verified examples

Each template is `{{ <call> }}` after the import line. `same, ...` repeats the previous call with extra parameters.

| Template | Output |
|---|---|
| `cheapest_energy_hours('sensor.energy_prices')` | `2024-01-02 13:00:00+01:00` |
| `cheapest_energy_hours('sensor.energy_prices', hours=3)` | `2024-01-02 12:00:00+01:00` |
| `cheapest_energy_hours('sensor.energy_prices', hours=3, include_tomorrow=true)` | `2024-01-03 03:00:00+01:00` |
| same, `mode='end'` | `2024-01-03 06:00:00+01:00` |
| same, `mode='average'` | `0.1` |
| same, `mode='list'` | `[0.1, 0.09, 0.11]` |
| same, `mode='min'` | `0.09` |
| same, `mode='time_min'` | `2024-01-03 04:00:00+01:00` |
| same, `mode='is_now'` | `False` |
| same, `mode='estimated_costs', kwh=4.5` | `0.45` |
| same, `time_format='time24'` | `03:00` |
| same, `time_format='isoformat'` | `2024-01-03T03:00:00+01:00` |
| same, `lowest=false` | `2024-01-02 17:00:00+01:00` |
| same, `latest_possible=true` | `2024-01-03 12:00:00+01:00` |
| same, `price_factor=1.21, mode='average', precision=3` | `0.121` |
| same, `split=true` | `2024-01-03 03:00:00+01:00` |
| same, `split=true, mode='list'` | `[0.1, 0.09, 0.08]` |
| `cheapest_energy_hours('sensor.energy_prices', hours=3, mode='is_now')` | `True` |
| `cheapest_energy_hours('sensor.energy_prices', hours=2.5, start='22:00', end='08:00')` | `2024-01-03 03:00:00+01:00` |
| `cheapest_energy_hours('sensor.energy_prices', hours=1.5, start='08:00', end='18:00', include_tomorrow=true)` | `2024-01-03 13:00:00+01:00` |
| `cheapest_energy_hours('sensor.energy_prices', hours='all', start='12:00', end='18:00', mode='average')` | `0.19833` |
| `cheapest_energy_hours('sensor.energy_prices', no_weight_points=2, weight=[2, 1, 1.5, 3, 3], look_ahead=true, mode='weighted_average')` | `0.13429` |
| `cheapest_energy_hours('sensor.energy_prices', mode='extreme_now', look_ahead=true)` | `False` |
| same, `price_tolerance='30%'` | `True` |
| `cheapest_energy_hours('sensor.energy_prices', hours=3, start='18:00', end='20:00')` | `1 error: 2.0 hours between start and end, where 3.0 hours are required` |
| `cheapest_energy_hours('sensor.energy_prices', hours=3, mode='cheapest')` | `1 error: Invalid mode 'cheapest' selected` |
| same, `value_on_error=false` | `False` |
| `cheapest_energy_hours('sensor.energy_prices', mode='percentile_high', percentile=0.2)` | `0.31` |
| `cheapest_energy_hours('sensor.energy_prices', mode='percentile_low', percentile=0.2)` | `0.19` |

## Common requests and the matching template

| User wants | Template |
|---|---|
| start time of the cheapest 3 hours, today and tomorrow | `{{ cheapest_energy_hours('sensor.energy_prices', hours=3, include_tomorrow=true, look_ahead=true) }}` in a sensor with `device_class: timestamp` |
| a binary sensor that is on during the cheapest 2 hours today | `{{ cheapest_energy_hours('sensor.energy_prices', hours=2, mode='is_now', value_on_error=false) }}` |
| run a device overnight (22:00 - 08:00) | trigger-based template sensor at 21:30 with `cheapest_energy_hours('sensor.energy_prices', hours=2.5, start='22:00', end='08:00')` and an automation with a `time` trigger `at:` that sensor |
| charge a car in the cheapest hours before a deadline | `cheapest_energy_hours('sensor.energy_prices', hours=hours_needed, start=now(), end=states('input_datetime.departure'), split=true, mode='is_now')` |
| on when the current price is (near) the lowest of today | `cheapest_energy_hours('sensor.energy_prices', mode='extreme_now', price_tolerance='10%')` |
| the most expensive hours (to avoid) | add `lowest=false` |
| prices from an action response | `cheapest_energy_hours(price_data=response['prices'], time_key='timestamp', value_key='price', hours=3)` |
| start and end in one template | `{% set r = cheapest_energy_hours('sensor.energy_prices', hours=3, mode='all') %}{{ r.start }} - {{ r.end }}` (isoformat strings) |
| text for a notification | add `time_format='time24'` |
