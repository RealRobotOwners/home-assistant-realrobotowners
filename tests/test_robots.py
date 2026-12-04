"""Detection rules and the review link."""

from urllib.parse import parse_qs, urlparse

from custom_components.realrobotowners.robots import (
    Robot,
    company_for,
    is_robot,
    model_slug_for,
    owned_answer,
    review_link,
)


def test_robot_by_entity_type():
    assert is_robot("Roborock", "S7", {"vacuum"})
    assert is_robot("Husqvarna", "Automower 430X", {"lawn_mower", "sensor"})


def test_litter_boxes_by_model_not_name():
    assert is_robot("PETKIT", "Pura Max", {"sensor"})
    assert is_robot("CATLINK", "Scooper Pro-X", {"switch"})
    assert is_robot("Neakasa", "M1", {"sensor"})


def test_not_robots():
    assert not is_robot("eufy", "eufyCam 3", {"camera"})
    assert not is_robot("PETKIT", "Eversweet Solo 2", {"sensor"})
    assert not is_robot("PETLIBRO", "Granary Smart Feeder", {"sensor"})
    assert not is_robot("PetSafe", "Smart Pet Door", {"lock"})
    assert not is_robot("Segway", "Ninebot Max G2", {"sensor"})
    assert not is_robot("Shark", "Air Purifier 6", {"fan"})
    assert not is_robot("Whisker", "Feeder-Robot", {"sensor"})


def test_company():
    assert company_for("Xiaomi", "roborock.vacuum.a70") == "roborock"
    assert company_for("Xiaomi", "dreame.vacuum.p2009") == "dreame"
    assert company_for("Xiaomi", "viomi.vacuum.v8") is None
    assert company_for("Whisker", "Litter-Robot 4") == "whisker"
    assert company_for("Segway", "Navimow i105") == "segway-navimow"


def test_model_only_when_sure():
    assert model_slug_for("whisker", "Whisker", "Litter-Robot 4") == "litter-robot-4"
    assert model_slug_for("husqvarna", "Husqvarna", "Automower 430X NERA") == "automower-430x"
    assert model_slug_for("mammotion", "Mammotion", "Luba 3 AWD 5000") == "luba-3-awd"
    assert model_slug_for("petkit", "PETKIT", "Pura Max") == "pura-max"
    assert model_slug_for("roborock", "Xiaomi", "roborock.vacuum.a70") is None
    assert model_slug_for("ecovacs", "Ecovacs", "yna5xi") is None


def test_owned_answers_match_the_form():
    assert owned_answer(20) == "Under 1 month"
    assert owned_answer(200) == "6 to 12 months"
    assert owned_answer(400) == "1 to 2 years"
    assert owned_answer(900) == "Over 2 years"


def test_link():
    robot = Robot("d1", "Litter-Robot 4", "Whisker", "Litter-Robot 4", None)
    url = review_link(robot, 400)
    assert url.startswith("https://realrobotowners.com/review/?")
    q = parse_qs(urlparse(url).query)
    assert q == {
        "company": ["whisker"],
        "robot": ["litter-robot-4"],
        "owned": ["1 to 2 years"],
        "from": ["home-assistant"],
    }
    unknown = Robot("d2", "robot", "Acme", "X1", None)
    assert parse_qs(urlparse(review_link(unknown, None)).query) == {"from": ["home-assistant"]}
