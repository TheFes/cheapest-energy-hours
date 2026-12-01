[![hacs_badge](https://img.shields.io/badge/HACS-Default-orange.svg)](https://github.com/custom-components/hacs)
![Version](https://img.shields.io/github/v/release/TheFes/cheapest-energy-hours)
[![Buy me a coffe](https://img.shields.io/static/v1.svg?label=%20&message=Buy%20me%20a%20coffee&color=6f4e37&logo=buy%20me%20a%20coffee&logoColor=white)](https://www.buymeacoffee.com/TheFes)
[![Paypal](https://img.shields.io/badge/PayPal-00457C?&color=00457c&logo=paypal&logoColor=white)](https://www.paypal.com/paypalme/thefes)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="/logo/TheFesCasa_logo_dark.png">
  <source media="(prefers-color-scheme: light)" srcset="/logo/TheFesCasa_logo_light.png">
  <img alt="Shows a black thefes.casa logo in light color mode and a white one in dark color mode." src="/logo/TheFesCasa_logo_light.png">
</picture>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="/logo/dark_logo.png">
    <source media="(prefers-color-scheme: light)" srcset="/logo/logo.png">
    <img alt="Shows a black logo Cheapest Energy hours logo in light color mode and a white one in dark color mode." src="/logo/dark_logo.png">
  </picture>
</p>

A Jinja macro to easily find the cheapest block of hours to know when to turn on your dryer (and much more)

# Why this macro

If your energy provider uses dynamic pricing, you might want to know when to turn on devices which consume a lot of power. It is relatively easy to find the lowest price on the day, but if it takes 3 hours for your dryer to complete, you might want to find the cheapest block of hours. It could be that the cheapest hour is not even in that block.
This macro comes to the rescue!

Funny note 😄 I don't have a dynamic price contract myself. It started as a challenge to myself to get it working, and gradually expanded to what it is now. I do have the Nordpool and ENTSO-E integrations installed to test, but I don't have real life scenarios implemented, so I'm also depending on your feedback to improve the macro even further. So please keep sending in issues/questions/other feedback.

In case you are able to reduce your energy bill by using this macro, please consider to buy me a cup of coffee ☕

# What does it do?

Installing this macro will not create any entities in Home Assistant. It will only provide you with a custom template which can be used in Jinja templating to create template sensors or template binary sensors yourself. In the [documentation](./documentation/0-how-to.md) you will find more information on how to do this, and some examples of real life configurations.

# What does it need?

To find the lowest price, basically the only thing the macro needs are the prices itself. Those can be provided in a sensor, like e.g. the custom Nordpool integration, using an action with an action response, like with the core Nordpool integration, or maybe from a csv-file.

# Requirements

* Home Assistant **2024.11** or newer

# How to install

Cheapest Energy Hours is available in the **Home Assistant Marketplace**, which is built into Home Assistant since 2026.11. Go to **Settings → Marketplace**, search for *Cheapest Energy Hours* and install it. The Marketplace also keeps the macro up to date for you.

[![Open your Home Assistant instance and open this repository in the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=TheFes&repository=cheapest-energy-hours&category=template)

On Home Assistant versions before 2026.11, you can install it the same way using [HACS](https://hacs.xyz/).

For a manual install, copy the contents of [`cheapest_energy_hours.jinja`](./cheapest_energy_hours.jinja) to a file in your `custom_templates` folder. Then run the `homeassistant.reload_custom_templates` action to load it.

# Quick start

Import the macro at the top of every template where you use it, and give it the price sensor and the number of hours you need:

```jinja
{% from 'cheapest_energy_hours.jinja' import cheapest_energy_hours %}
{{ cheapest_energy_hours('sensor.energy_prices', hours=3, include_tomorrow=true) }}
```
→ `2024-01-03 03:00:00+01:00`, the start of the cheapest block of 3 hours today and tomorrow

```jinja
{{ cheapest_energy_hours('sensor.energy_prices', hours=3, include_tomorrow=true, mode='average') }}
```
→ `0.1`, the average price in that block

> [!TIP]
> Pass every setting by name (`hours=3`), not by position. Only the sensor can safely be passed as first value.

# Documentation

0. [How to use this macro](./documentation/0-how-to.md)
1. [Source data](./documentation/1-source_data.md)
2. [Basic data selection](./documentation/2-basic_data.md)
3. [Advanced data selection (using weight factors)](./documentation/3-advanced_data.md)
4. [Data output](./documentation/4-data_output.md)
5. [Error handling](./documentation/5-error_handling.md)
6. [Examples](./documentation/6-examples.md)

The [energy price sensor blueprint](./documentation/blueprints/energy_price_sensor.md) creates a price sensor for integrations which only provide the prices with an action, like the core Nordpool, Tibber, EnergyZero and EasyEnergy integrations.

## Using an AI assistant?

Point it to [`llms.txt`](./llms.txt) or directly to [`documentation/llm-reference.md`](./documentation/llm-reference.md). That single page holds the complete signature, every parameter with its accepted values, all output modes, the error messages and a set of verified examples, written so a language model can use the macro correctly.

# Thanks to

* [@rrozema](https://github.com/rrozema) for testing and providing feedback on the blueprint for the energy price sensor
* [@basbruss](https://github.com/basbruss) for providing the output mode and a lot of other additions!
* [@hmmbob](https://github.com/hmmbob) for reviewing the 5.0.0 documentation
* All users of the macro, especially those who provide valuable feedback in questions, issue reports or feature requests
