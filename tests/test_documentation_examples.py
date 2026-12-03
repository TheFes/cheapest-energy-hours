"""The examples in README.md, documentation/ and example_package/ must keep working.

The example data, the verified examples in documentation/llm-reference.md, the
quick start in README.md, the example output on the data output page and the
error table are read from the files themselves, so they can't drift from the
macro. The templates in the YAML examples are taken from the code blocks and
rendered with stubbed entities.
"""
import json
import re
from datetime import datetime, timedelta
from pathlib import Path

import pytest
import yaml

from .conftest import add_entity, call_macro, make_price_data, render, set_tz

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "documentation"
TZ = "Europe/Amsterdam"
IMPORT = "{% from 'cheapest_energy_hours.jinja' import cheapest_energy_hours %}"


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def code_blocks(path: str, language: str) -> list[str]:
    return re.findall(rf"^```{language}\n(.*?)^```", read(path), re.M | re.S)


def block(path: str, language: str, contains: str) -> str:
    found = [b for b in code_blocks(path, language) if contains in b]
    assert len(found) == 1, f"{contains!r} found in {len(found)} {language} blocks in {path}"
    return found[0]


def find_key(data, key):
    """Yield all values of `key` in a nested YAML structure."""
    if isinstance(data, dict):
        for k, v in data.items():
            if k == key:
                yield v
            yield from find_key(v, key)
    elif isinstance(data, list):
        for item in data:
            yield from find_key(item, key)


# ---------------------------------------------------------------------------
# example data, read from documentation/llm-reference.md
# ---------------------------------------------------------------------------

def _example_prices():
    text = read("documentation/llm-reference.md")
    section = text.split("## Example data", 1)[1].split("\n## ", 1)[0]
    rows = dict(re.findall(r"^\| (today|tomorrow) \|(.+)\|$", section, re.M))
    return {day: [float(p) for p in rows[day].split("|")] for day in ("today", "tomorrow")}


PRICES = _example_prices()


def tz():
    from zoneinfo import ZoneInfo

    return ZoneInfo(TZ)


def day(offset: int = 0) -> datetime:
    return datetime(2024, 1, 2, tzinfo=tz()) + timedelta(days=offset)


def at(hour: int, minute: int = 0, offset: int = 0) -> datetime:
    return day(offset).replace(hour=hour, minute=minute)


NOW = (12, 0)


@pytest.fixture(autouse=True)
def energy_prices():
    """sensor.energy_prices with the example data, Amsterdam time, now 12:00."""
    set_tz(TZ)
    add_entity(
        "sensor.energy_prices",
        0.15,
        raw_today=make_price_data(day(), 60, PRICES["today"]),
        raw_tomorrow=make_price_data(day(1), 60, PRICES["tomorrow"]),
    )


def tpl(source: str, now: datetime | None = None, **variables) -> str:
    return render(IMPORT + source, now=now or at(*NOW), **variables).strip()


def test_example_data_complete():
    assert [len(PRICES[d]) for d in ("today", "tomorrow")] == [24, 24]


# ---------------------------------------------------------------------------
# documentation/llm-reference.md verified examples
# ---------------------------------------------------------------------------

def _llm_reference_rows():
    text = read("documentation/llm-reference.md")
    section = text.split("## Verified examples", 1)[1].split("\n## ", 1)[0]
    rows, base = [], None
    for template, expected in re.findall(r"^\| `?(.+?)`? \| `(.+)` \|$", section, re.M):
        if template.startswith("same, "):
            call = base[:-1] + ", " + template[len("same, "):].strip("`") + ")"
        else:
            call = base = template
        rows.append(pytest.param(call, expected, id=call))
    assert len(rows) > 20
    return rows


@pytest.mark.parametrize(("call", "expected"), _llm_reference_rows())
def test_llm_reference_verified_examples(call, expected):
    assert tpl("{{ " + call + " }}") == expected


def test_llm_reference_source_settings_match_macro():
    """Every source_settings value in the reference exists in the macro."""
    macro = read("cheapest_energy_hours.jinja")
    text = read("documentation/llm-reference.md")
    section = text.split("### Source settings", 1)[1].split("\n## ", 1)[0]
    names = re.findall(r"`([a-z-]+)`", "\n".join(re.findall(r"^\| (.+?) \|", section, re.M)))
    settings = macro.split("_source_settings = {", 1)[1].split("}", 1)[0]
    assert set(names) == set(re.findall(r"'([a-z-]+)': \[", settings))


def test_source_data_table_settings_exist():
    macro = read("cheapest_energy_hours.jinja")
    rows = re.findall(r"^\|\[.+?\]\(.+?\)\|\w+\|(.*?)\|", read("documentation/1-source_data.md"), re.M)
    names = [n for cell in rows for n in re.findall(r"`([^`]+)`", cell)]
    assert "entso-e" in names
    for name in names:
        assert f"'{name}':" in macro, name


# ---------------------------------------------------------------------------
# README.md quick start
# ---------------------------------------------------------------------------

def test_readme_quick_start():
    text = read("README.md")
    examples = re.findall(r"```jinja\n(.*?)```\n→ `(.+?)`", text, re.S)
    assert len(examples) == 2
    for source, expected in examples:
        source = source if "import" in source else IMPORT + source
        assert render(source, now=at(*NOW)).strip().splitlines()[-1] == expected


# ---------------------------------------------------------------------------
# documentation/1-source_data.md
# ---------------------------------------------------------------------------

class TestSourceData:
    def test_example_custom_attributes(self):
        rows = make_price_data(day(), 60, PRICES["today"])
        add_entity(
            "sensor.cheap_energy",
            0.15,
            forecast_today=[{"datetime": r["start"], "value": r["value"]} for r in rows],
            prices_tomorrow=[],
        )
        source = block("documentation/1-source_data.md", "jinja", "sensor.cheap_energy")
        assert tpl(source + "{{ output }}") == "2024-01-02 13:00:00+01:00"

    def test_action_response(self):
        config = yaml.safe_load(block("documentation/1-source_data.md", "yaml", "energyzero"))
        entry = config["template"][0]
        action = entry["actions"][0]
        assert action["response_variable"] == "prices"
        response = {
            "prices": [
                {"timestamp": r["start"], "price": r["value"]}
                for r in make_price_data(day(), 60, PRICES["today"] + PRICES["tomorrow"])
            ]
        }
        state = entry["sensor"][0]["state"]
        # 3.5 hours from now (12:00) until tomorrow midnight: 02:30 - 06:00
        assert render(state, now=at(*NOW), prices=response).strip() == "2024-01-03 02:30:00+01:00"

    def _converted(self, path_contains, entity):
        sensor = yaml.safe_load(block("documentation/1-source_data.md", "yaml", path_contains))["template"][0]["sensor"][0]
        assert entity in sensor["state"]
        attrs = {
            name: yaml.safe_load(render(source, now=at(*NOW)).strip().replace("'", '"'))
            for name, source in sensor["attributes"].items()
        }
        add_entity("sensor.converted", render(sensor["state"], now=at(*NOW)).strip(), **attrs)
        return attrs

    def test_omie_template_sensor(self):
        add_entity(
            "sensor.omie_spot_price_es",
            0.15,
            today_hours={at(h): p for h, p in enumerate(PRICES["today"])},
            tomorrow_hours={at(h, offset=1): p for h, p in enumerate(PRICES["tomorrow"])},
        )
        attrs = self._converted("omie", "sensor.omie_spot_price_es")
        assert [len(attrs["raw_today"]), len(attrs["raw_tomorrow"])] == [24, 24]
        result = call_macro(now=at(*NOW), sensor="sensor.converted", hours=3, include_tomorrow=True)
        assert result == at(3, offset=1)

    def test_omie_without_tomorrow(self):
        add_entity("sensor.omie_spot_price_es", 0.15,
                   today_hours={at(h): p for h, p in enumerate(PRICES["today"])},
                   tomorrow_hours={at(h, offset=1): None for h in range(24)})
        attrs = self._converted("omie", "sensor.omie_spot_price_es")
        assert attrs["raw_tomorrow"] == []

    def test_pvpc_template_sensor(self):
        prices = {f"price_{h:02d}h": p for h, p in enumerate(PRICES["today"])}
        prices |= {f"price_next_day_{h:02d}h": p for h, p in enumerate(PRICES["tomorrow"])}
        add_entity("sensor.esios_pvpc", 0.15, tariff="2.0TD", **prices)
        attrs = self._converted("esios_pvpc", "sensor.esios_pvpc")
        assert attrs["raw_today"][0]["start"] == at(0).isoformat()
        assert attrs["raw_tomorrow"][0]["start"] == at(0, offset=1).isoformat()
        assert [len(attrs["raw_today"]), len(attrs["raw_tomorrow"])] == [24, 24]
        result = call_macro(now=at(*NOW), sensor="sensor.converted", hours=3, include_tomorrow=True)
        assert result == at(3, offset=1)


# ---------------------------------------------------------------------------
# documentation/2-basic_data.md and 3-advanced_data.md
# ---------------------------------------------------------------------------

def _cheap_energy_sensor(slot_minutes=60):
    prices = PRICES["today"] + PRICES["tomorrow"]
    if slot_minutes == 15:
        prices = [p for p in prices for _ in range(4)]
    add_entity("sensor.cheap_energy", 0.15, prices=make_price_data(day(), slot_minutes, prices))


def test_basic_data_example():
    _cheap_energy_sensor()
    source = block("documentation/2-basic_data.md", "jinja", "hours=2.25")
    # 2.25 hours between 12:00 today and 19:00 tomorrow: 12:45 - 15:00 tomorrow
    assert tpl(source + "{{ output }}") == "2024-01-03 12:45:00+01:00"


def test_advanced_data_example():
    _cheap_energy_sensor()
    source = block("documentation/3-advanced_data.md", "jinja", "weight=[2, 1, 1.5, 3, 3]")
    assert tpl(source + "{{ output }}") == "2024-01-02 12:00:00+01:00"
    assert tpl(source + "{{ output }}", now=at(23)) == "2024-01-02 12:00:00+01:00"


def test_advanced_data_minute_weights():
    add_entity("sensor.electricity_prices", 0.15, prices=quarter_hour_prices())
    entry = yaml.safe_load(block("documentation/3-advanced_data.md", "yaml", "no_weight_points=60"))["template"][0]
    assert entry["triggers"][0]["at"] == "21:30:00"
    state = entry["sensor"][0]["state"]
    result = render(state, now=at(21, 30)).strip()
    start = datetime.fromisoformat(result)
    assert at(22) <= start <= at(8, offset=1) - timedelta(minutes=10)
    # the docs' kwh: per-minute Wh summed and converted to kWh
    estimated = render(state.replace("mode='start'", "mode='estimated_costs'"), now=at(21, 30)).strip()
    assert float(estimated) > 0


def quarter_hour_prices():
    prices = [p for p in PRICES["today"] + PRICES["tomorrow"] for _ in range(4)]
    return make_price_data(day(), 15, prices)


# ---------------------------------------------------------------------------
# documentation/4-data_output.md example output
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("contains", ["kwh=4.5, mode='all'", "split=true, mode='all'"])
def test_data_output_examples(contains):
    text = read("documentation/4-data_output.md")
    call, output = [
        (c, o) for c, o in re.findall(r"^`(cheapest_energy_hours\(.+?\))`\n```json\n(.*?)```", text, re.M | re.S)
        if contains in c
    ][0]
    result = tpl("{{ " + call + " | tojson }}")
    assert json.loads(result) == json.loads(output)


# ---------------------------------------------------------------------------
# documentation/5-error_handling.md
# ---------------------------------------------------------------------------

def _error_patterns():
    rows = re.findall(r"^\|(.+?)\|.+\|$", read("documentation/5-error_handling.md"), re.M)
    rows = [r for r in rows if r not in ("Message", "---")]
    return [re.compile("^" + re.sub(r"\\\{\w+\\\}", ".+?", re.escape(r)) + "$") for r in rows]


ERROR_CASES = {
    "no sensor": dict(),
    "no data in sensor": dict(sensor="sensor.empty"),
    "invalid price_data": dict(price_data="prices"),
    "time key": dict(price_data=make_price_data(datetime(2024, 1, 2), 60, [0.1] * 24), time_key="time"),
    "value key": dict(price_data=make_price_data(datetime(2024, 1, 2), 60, [0.1] * 24), value_key="price"),
    "mode": dict(sensor="sensor.energy_prices", mode="cheapest"),
    "percentile": dict(sensor="sensor.energy_prices", mode="percentile_high", percentile=1.1),
    "boolean": dict(sensor="sensor.energy_prices", look_ahead="banana"),
    "price_tolerance": dict(sensor="sensor.energy_prices", price_tolerance="a lot"),
    "kwh": dict(sensor="sensor.energy_prices", kwh="much", mode="estimated_costs"),
    "program": dict(sensor="sensor.energy_prices", program="Dishwasher"),
    "start after end": dict(sensor="sensor.energy_prices", start="14:00", end="12:00"),
    "hours between": dict(sensor="sensor.energy_prices", hours=3, start="18:00", end="20:00"),
    "datapoints": dict(sensor="sensor.energy_prices", hours=3, start="22:00", end="06:00", look_ahead=True, include_today=False),
}


@pytest.mark.parametrize("case", ERROR_CASES)
def test_error_messages_are_documented(case):
    kwargs = ERROR_CASES[case]
    if case == "no sensor":
        from .conftest import STATES

        STATES.clear()
    if case == "no data in sensor":
        add_entity("sensor.empty", "on", prices=[])
    result = call_macro(now=at(*NOW), **kwargs)
    assert isinstance(result, str) and re.match(r"^1 error: ", result), result
    message = result[len("1 error: "):]
    assert any(p.match(message) for p in _error_patterns()), message


def test_error_examples_on_page():
    text = block("documentation/5-error_handling.md", "text", "1 error")
    for line in text.strip().splitlines():
        call = {
            "1 error: Invalid mode 'cheapest' selected": dict(mode="cheapest"),
            "2 errors: Boolean input expected for look_ahead, 'banana' can not be processed as a boolean, Boolean input expected for lowest, 'x' can not be processed as a boolean": dict(look_ahead="banana", lowest="x"),
        }[line]
        assert call_macro(now=at(*NOW), sensor="sensor.energy_prices", **call) == line


# ---------------------------------------------------------------------------
# documentation/6a-dishwasher_overnight.md and 6b-charge_car.md
# ---------------------------------------------------------------------------

class TestDishwasher:
    def _sensor(self, contains):
        configs = [yaml.safe_load(b) for b in code_blocks("documentation/6a-dishwasher_overnight.md", "yaml")]
        config = [c for c in configs if contains(c)][0]
        return config["template"][0], config["automation"][0]

    def test_basic(self):
        template, automation = self._sensor(lambda c: "availability" not in c["template"][0]["sensor"][0])
        assert [t["at"] for t in template["triggers"]][0] == ["19:30", "20:30", "21:30"]
        state = template["sensor"][0]["state"]
        for now in (at(19, 30), at(20, 30), at(21, 30)):
            assert render(state, now=now).strip() == "2024-01-03 03:00:00+01:00"
        assert automation["triggers"][0]["at"] == "sensor.dishwasher_start_time"
        assert automation["actions"][0]["action"] == "switch.turn_on"

    def test_after_midnight_same_period(self):
        """Without the data of yesterday, the result is still within the night."""
        add_entity("sensor.energy_prices", 0.15,
                   raw_today=make_price_data(day(1), 60, PRICES["tomorrow"]), raw_tomorrow=[])
        template, _ = self._sensor(lambda c: "availability" not in c["template"][0]["sensor"][0])
        assert render(template["sensor"][0]["state"], now=at(1, offset=1)).strip() == "2024-01-03 03:00:00+01:00"

    def test_advanced(self):
        template, automation = self._sensor(lambda c: "availability" in c["template"][0]["sensor"][0])
        sensor = template["sensor"][0]
        add_entity("binary_sensor.dishwasher_door", "off")
        add_entity("binary_sensor.dishwasher_remote_active", "on")
        assert render(sensor["availability"]).strip() == "True"
        assert render(sensor["state"], now=at(23)).strip() == "2024-01-03 03:00:00+01:00"
        add_entity("binary_sensor.dishwasher_door", "on")
        assert render(sensor["availability"]).strip() == "False"
        assert automation["actions"][0]["target"]["entity_id"] == "switch.start_dishwasher"


class TestChargeCar:
    def _sensor(self):
        config = yaml.safe_load(block("documentation/6b-charge_car.md", "yaml", "binary_sensor"))
        return config["template"][0]["binary_sensor"][0]

    def test_is_now_with_split(self):
        sensor = self._sensor()
        assert "split=true" in sensor["state"]
        add_entity("sensor.remaining_charge_time", 120)
        add_entity("input_datetime.leave_home_again", "2024-01-03 07:00:00")
        add_entity("device_tracker.car", "home")
        add_entity("binary_sensor.charger_connected", "on")
        assert render(sensor["availability"]).strip() == "True"
        # cheapest 2 hours between now and 07:00 tomorrow: 03:00 - 05:00 tomorrow
        assert render(sensor["state"], now=at(13, 10)).strip() == "False"
        assert render(sensor["state"], now=at(3, 10, offset=1)).strip() == "True"
        # with 1 hour left, the cheapest hour is 04:00 - 05:00
        add_entity("sensor.remaining_charge_time", 60)
        assert render(sensor["state"], now=at(3, 10, offset=1)).strip() == "False"
        assert render(sensor["state"], now=at(4, 10, offset=1)).strip() == "True"


# ---------------------------------------------------------------------------
# example_package/README.md
# ---------------------------------------------------------------------------

def test_example_package_templates():
    _cheap_energy_sensor()
    add_entity("sensor.nordpool_kwh_nl_eur", 0.15,
               raw_today=make_price_data(day(), 60, PRICES["today"]),
               raw_tomorrow=make_price_data(day(1), 60, PRICES["tomorrow"]))
    plot = {"data": [0.1, 0.5, 0.5, 0.2], "no_weight_points": 4, "kwh_used": 1.3}
    add_entity("sensor.energy_plots", "ok", energy_plots={"Your Description": plot})
    add_entity("input_text.energy_plot", json.dumps(plot["data"]))
    blocks = [b for b in code_blocks("example_package/README.md", "jinja") if "cheapest_energy_hours(" in b]
    assert len(blocks) == 3
    for source in blocks:
        assert render(source, now=at(*NOW)).strip() == "2024-01-02 13:00:00+01:00", source


# ---------------------------------------------------------------------------
# all YAML and links
# ---------------------------------------------------------------------------

MARKDOWN = sorted(
    [p.relative_to(ROOT).as_posix() for p in DOCS.rglob("*.md")] + ["README.md", "example_package/README.md"]
)


@pytest.mark.parametrize("path", MARKDOWN)
def test_yaml_blocks_parse_and_use_current_syntax(path):
    for source in code_blocks(path, "yaml"):
        config = yaml.safe_load(source)
        assert not list(find_key(config, "platform")), f"use 'trigger:'/'condition:' instead of 'platform:' in {path}"
        assert not list(find_key(config, "service")), f"use 'action:' instead of 'service:' in {path}"
        for name in ("trigger", "condition", "action"):
            # the plural keys are used for lists of triggers, conditions and actions
            assert not [v for v in find_key(config, name) if isinstance(v, list)], f"use '{name}s:' in {path}"


def _anchor(heading: str) -> str:
    heading = re.sub(r"[^\w\- ]", "", heading.strip().lower())
    return heading.replace(" ", "-")


@pytest.mark.parametrize("path", MARKDOWN)
def test_relative_links_resolve(path):
    file = ROOT / path
    for link in re.findall(r"\]\((?!https?://|<https?://)([^)]+)\)", read(path)):
        target, _, anchor = link.partition("#")
        target_file = (file.parent / target).resolve() if target else file
        if target.startswith("/"):
            target_file = ROOT / target.lstrip("/")
        assert target_file.exists(), f"{link} in {path}"
        if anchor and target_file.suffix == ".md":
            headings = re.findall(r"^#+ (.+)$", target_file.read_text(encoding="utf-8"), re.M)
            anchors = {_anchor(re.sub(r"<.*?>|\*|`", "", h)) for h in headings}
            assert anchor in anchors, f"{link} in {path}"


def test_llms_txt_links_point_to_existing_files():
    text = read("llms.txt")
    prefix = "https://github.com/TheFes/cheapest-energy-hours/blob/main/"
    links = re.findall(r"\]\((https?://[^)]+)\)", text)
    assert links
    for link in links:
        assert link.startswith(prefix), link
        assert (ROOT / link[len(prefix):]).is_file(), link
