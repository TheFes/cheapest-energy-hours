# HOW TO USE THIS MACRO

The information below explains how to use the macro in several sections, each section explains how the different related parameters of the macro work.

## IMPORTING THE MACRO

Every template that uses the macro must import it first:

```jinja
{% from 'cheapest_energy_hours.jinja' import cheapest_energy_hours %}
```

Then call it with the price sensor (or the `price_data` from an action response) and the settings you need:

```jinja
{{ cheapest_energy_hours('sensor.energy_prices', hours=3, include_tomorrow=true) }}
```

The sensor is the only value which can be passed by position (as the first value). Pass all other parameters by name, like `hours=3`.

## 🚨 IMPORTANT NOTES 🚨

* The result of the macro will automatically be updated on every change of the entities which are referred to, and at the start of every minute. If for some reason you want to limit this to specific times, you can use a [trigger based template sensor](https://www.home-assistant.io/integrations/template/#trigger-based-template-binary-sensors-buttons-images-numbers-selects-and-sensors) and choose when it should update by adding the right triggers.
* The macro returns native types: a datetime, a number, a boolean, a list or a dictionary, depending on the [output mode](./4-data_output.md#output-modes). In case of an error it returns a text with the [error message](./5-error_handling.md).
* The macro requires Home Assistant 2024.11 or newer.

## CONTENTS
1. [Source data](./1-source_data.md)
2. [Basic data selection](./2-basic_data.md)
3. [Advanced data selection (using weight factors)](./3-advanced_data.md)
4. [Data output](./4-data_output.md)
5. [Error handling](./5-error_handling.md)
6. [Examples](./6-examples.md)

Using an AI assistant to write your templates? Point it to the [reference for AI assistants](./llm-reference.md).

### NAVIGATION
[NEXT: SOURCE DATA](./1-source_data.md)
