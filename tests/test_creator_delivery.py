import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from creator_delivery import should_recharge


def test_low_balance_triggers_recharge_decision() -> None:
    assert should_recharge(0.50, 1.00) is True
    assert should_recharge(5.00, 1.00) is False
