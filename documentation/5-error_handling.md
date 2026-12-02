# 5. ERROR HANDLING

The macro will return an error message as output in case of incorrect input. The message starts with the number of errors, followed by the errors themselves, separated by a comma. For example:

```text
1 error: Invalid mode 'cheapest' selected
2 errors: Boolean input expected for look_ahead, 'banana' can not be processed as a boolean, Boolean input expected for lowest, 'x' can not be processed as a boolean
```

Use [`value_on_error`](./4-data_output.md) to return something else (like `false` or `none`) instead of the message, and `debug=true` to see all input and the data the macro used.

|Message|What to do|
|---|---|
|No valid sensor found|No `sensor` (or `price_data`) was provided, and the macro could not find a sensor with the attributes set in `attr_today` and `attr_tomorrow`. Provide the `sensor`|
|No valid data in {sensor}|The provided sensor does not have valid data to work with. The sensor might be unavailable, or you need to provide the right `attr_today`, `attr_tomorrow` or `attr_all`|
|No valid data in provided price_data|`price_data` is not a list of dictionaries|
|Time key '{time_key}' not found in data|The time key can not be found in the source data, you might need to provide a `time_key` parameter|
|Value key '{value_key}' not found in data|The value key can not be found in the source data, you might need to provide a `value_key` parameter|
|Invalid mode '{mode}' selected|An invalid value for the `mode` parameter was provided, check the [output modes](./4-data_output.md#output-modes)|
|Numeric input between 0 and 1 expected for percentile, '{value}' can not be processed as a fraction|`percentile` must be a number from `0` to `1` when using `mode='percentile_high'`, `mode='percentile_low'` or `mode='all'`|
|Boolean input expected for {parameter}, '{value}' can not be processed as a boolean|The mentioned parameter (`include_today`, `include_tomorrow`, `look_ahead`, `lowest` or `latest_possible`) expects a boolean input. You can provide values like `0`, `false`, `"True"` but not `"banana"`|
|Numeric input or percentage expected for price_tolerance, '{value}' can not be processed as a float or percentage|`price_tolerance` should be a number like `0.02` or a percentage like `"5%"`|
|Numeric input expected for kwh, '{value}' can not be processed as a float|`kwh` should be a number like `1.5` or `"1.5"`|
|Selected program '{program}' is not available or has no data|The value provided for the `program` parameter can not be found in the energy plot sensor, or has no data|
|Selected start parameter is after the end parameter|The start time is after the end time, check if `include_today` and `include_tomorrow` are set correctly, and if `look_ahead` is working correctly in combination with your `end` parameter|
|{hours} hours between start and end, where {hours} hours are required|The start and end time are not providing enough hours for the `hours` parameter. Check if `include_today` and `include_tomorrow` are set correctly, and if `look_ahead` is working correctly in combination with your `end` parameter|
|Invalid combination of source data points per hour '{number}' and number of weight points '{number}'|The number of weight points does not match with the datapoints per hour provided by the sensor. If you e.g. have quarterly prices, you can't have 3 weight points per hour, as 20 is not divisible by 15|
|{number} datapoints ({hours} hours) in selection, where {number} ({hours} hours) are expected|There is not enough data to match your input. This can happen if you e.g. want a consecutive block of 4 hours, and you only use today's data for future hours, when it's already after 21:00, or if the data of tomorrow is not available yet|


### NAVIGATION
[PREVIOUS: DATA OUTPUT](./4-data_output.md) | [CONTENTS](./0-how-to.md) | [NEXT: EXAMPLES](./6-examples.md)
