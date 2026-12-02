"""The energy plot script only accepts energy sensors, and converts them to kWh (issue #234)."""
import ast
from pathlib import Path

import pytest
import yaml

from .conftest import add_entity, render

SCRIPT = yaml.safe_load((Path(__file__).resolve().parent.parent / "example_package" / "script.yaml").read_text())["plot_energy_usage"]


def native(text: str):
    """Home Assistant renders templates to native types with literal_eval."""
    try:
        return ast.literal_eval(text.strip())
    except (ValueError, SyntaxError):
        return text.strip()


def variables(sensor: str, **script_vars) -> dict:
    """Render the variables steps of the script like Home Assistant does (native types)."""
    values = dict(sensor=sensor, **script_vars)
    for step in SCRIPT["sequence"]:
        for name, source in step.get("variables", {}).items():
            values[name] = native(render(source, **values)) if isinstance(source, str) else source
    return values


def check(values: dict) -> bool:
    """The if-condition which stops the script for a sensor without an energy unit."""
    step = next(s for s in SCRIPT["sequence"] if "unit_factor" in str(s.get("if", "")))
    return render(step["if"], **values).strip() == "True"


def sensor_state(values: dict):
    loop = next(s for s in SCRIPT["sequence"] if "repeat" in s)["repeat"]["sequence"][0]["variables"]
    return native(render(loop["sensor_state"], **values))


@pytest.mark.parametrize(
    ("unit", "state", "kwh"),
    [("kWh", "12.5", 12.5), ("Wh", "12500", 12.5), ("MWh", "0.0125", 12.5), ("MJ", "45", 12.5)],
)
def test_energy_units_are_converted_to_kwh(unit, state, kwh):
    add_entity("sensor.dishwasher_energy", state, unit_of_measurement=unit, device_class="energy")
    values = variables("sensor.dishwasher_energy", description="Dishwasher", no_weight_points=4)
    assert not check(values)
    assert sensor_state(values) == pytest.approx(kwh)


@pytest.mark.parametrize("attributes", [dict(unit_of_measurement="W", device_class="power"), dict()])
def test_other_sensors_stop_the_script(attributes):
    add_entity("sensor.dishwasher_power", "1850", **attributes)
    values = variables("sensor.dishwasher_power", description="Dishwasher", no_weight_points=4)
    assert check(values)
    step = next(s for s in SCRIPT["sequence"] if "unit_factor" in str(s.get("if", "")))
    notification, stop = step["then"]
    assert notification["action"] == "persistent_notification.create"
    message = render(notification["data"]["message"], **values)
    assert "sensor.dishwasher_power is not an energy sensor" in message
    assert stop["error"] is True


def test_weight_points_at_least_one():
    add_entity("sensor.dishwasher_energy", "1", unit_of_measurement="kWh")
    assert variables("sensor.dishwasher_energy", no_weight_points=0)["no_weight_points"] == 1
