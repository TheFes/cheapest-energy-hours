# 2. BASIC DATA

## 🚨 IMPORTANT NOTES 🚨

* `start` and `end`
  * When a time string `start` is later than the `end` (e.g. `start='22:00', end='06:00'`), the macro places the period over midnight based on the current time. This correction is not applied in case the start or end is provided including the date (e.g. when the state of an input_datetime which includes the date is used). `include_tomorrow` is not needed for such a period, and has no effect on it.
    - now() between `06:00` and `23:59`: `start` is today at `22:00` and `end` is tomorrow at `06:00` \
      Around `14:00` the output **_might change_** as the data for tomorrow will be added.
    - now() between `00:00` and `05:59`: `start` is yesterday at `22:00` and `end` is today at `06:00` \
      If your source no longer has the data of yesterday after midnight, the output **_might change_** at `00:00`. To avoid issues with changing data, it might be best to use a [trigger based template sensor](https://www.home-assistant.io/integrations/template/#trigger-based-template-binary-sensors-buttons-images-numbers-selects-and-sensors) and trigger it e.g. an hour before your `start` setting, or use `look_ahead=true`.
  * In case a time string like `"16:00"` is provided for the `end` time, this will be the time today if `include_tomorrow` is not provided or set to `false`. When set to `true`, it will be the same time tomorrow. "Tomorrow" is relative to the moment the template renders, so after midnight the `end` moves a day further. If no data for that day is available, it will in practice be next midnight.
  * `look_ahead` doesn't automatically include the data of tomorrow if it is currently after the time set for `end`. That will just make the data selection empty and an error message will be the output of the macro.
  * If `look_ahead` is set to `true`, the start date will always be in the future, unless `mode='is_now'` is set.
  * Setting `look_ahead` to `true` will move your data range, and the macro has no knowledge about the data in the past. So if the cheapest time is e.g. `13:00`, there will be a new cheapest time after that hour is passed. To avoid issues with changing data, it might be best to use a [trigger based template sensor](https://www.home-assistant.io/integrations/template/#trigger-based-template-binary-sensors-buttons-images-numbers-selects-and-sensors).
* conversion of input to match source data and/or provided `program`, `weight` or `no_weight_points` (see [3. ADVANCED DATA](./3-advanced_data.md))
  * `hours`, `start` and `end` will be converted to be divisible by 5, 10, 12, 15 or 30 minutes (whatever is closest to the current setting), `hours` and `end` will be rounded up, `start` will be rounded down. If there is a conflict between 2 of these calculations (e.g. `hours` is divisible by 12 minutes, and `start` by 10 minutes), they will all be converted to be divisible by 5 minutes.
  * With `weight` at a finer resolution than the price data (e.g. `no_weight_points=60` on 15-minute prices) `start` and `end` are only rounded to a whole weight point (see [3. ADVANCED DATA](./3-advanced_data.md#weights-finer-than-the-price-data)).

## PARAMETERS

### **hours** <span style="color:grey">_float or 'all' (default: 1)_</span>
The number of consecutive hours to be used. It can be any number. If it is not a whole number, it will be converted so that the number of minutes are divisible by either 5, 10, 12, 15 or 30 minutes. Can be set to `'all'` to include all hours between the start and end time. When `weight` is provided and `hours` isn't, the number of hours is based on the weight (see [3. ADVANCED DATA](./3-advanced_data.md)).
***
### **start** <span style="color:grey">_time string, datetime (string), number (default: 00:00)_</span>
The start time to take into consideration for the value selection. By default it will be last midnight.
Time strings should be in 24-hour format, so e.g. `16:30`. If `include_today` is set to `false`, it will be the time tomorrow, otherwise it will be today. If set to a numeric value, it will be treated as a timestamp. So if you use something like `3600`, it will be 01:00 UTC on 1st of January 1970. Anything that can be converted to a datetime using `as_datetime` will work. In case a datetime string or number is used, the date from the resulting datetime value is leading. `include_today` and `include_tomorrow` will not be used for the start time then. The minutes of the start time will be recalculated to 5, 10, 12, 15 or 30 minutes.
***
### **end** <span style="color:grey">_time string, datetime (string), number (default: 00:00)_</span>
The end time to take into consideration for the value selection. By default it is set to next midnight. If `include_tomorrow` is set, it will be midnight between tomorrow and the day after tomorrow.
Time strings should be in 24-hour format, so e.g. `16:30`. If `include_tomorrow` is set to `true`, it will be the time tomorrow, otherwise it will be today. If set to a numeric value, it will be treated as a timestamp, so if you use something like `3600` it will be 01:00 UTC on 1st of January 1970. Anything that can be converted to a datetime using `as_datetime` will work. In case a datetime string or number is used, the date from the resulting datetime value is leading. `include_today` and `include_tomorrow` will not be used for the end time then. The minutes of the end time will be recalculated to 5, 10, 12, 15 or 30 minutes.
***
### **include_today** <span style="color:grey">_boolean (default: true)_</span>
Determines if the data of today should be used. Only used when no `start` parameter is provided, or if a time string is used for the `start` parameter.
***
### **include_tomorrow** <span style="color:grey">_boolean (default: false)_</span>
Determines if the data of tomorrow should be used. Only used when no `end` parameter is provided, or if a time string is used for the `end` parameter. If you want to use a period that spans the night, where the start time is later than the end time (e.g. 20:00 - 6:00), just provide the start and end time. `include_tomorrow` is not needed then.
***
### **look_ahead** <span style="color:grey">_boolean (default: false)_</span>
To only include prices as of now, set this to `true`. If combined with `start`, the latest time of the two is used (so if the `start` parameter is set to a future time, that time will be leading, if it is set to a time in the past, the current time will be leading). If not combined with the parameter `start`, you can achieve the same by using `start=now()`

## EXAMPLE

```jinja
{% from 'cheapest_energy_hours.jinja' import cheapest_energy_hours %}
{% set output = cheapest_energy_hours(sensor='sensor.cheap_energy', hours=2.25, start='12:00', end=today_at('19:00') + timedelta(days=1), look_ahead=true) %}
```

### NAVIGATION
[PREVIOUS: SOURCE DATA](./1-source_data.md) | [CONTENTS](./0-how-to.md) | [NEXT: ADVANCED DATA](./3-advanced_data.md)
