from dataclasses import dataclass
import argparse
from collections.abc import Sequence
from typing import Any

from infrai_client import InfraiClient


@dataclass(frozen=True)
class DeliveryRequest:
    creator: str
    asset_name: str
    subscriber_email: str
    balance: float
    recharge_threshold: float = 1.0
    recharge_amount: float = 10.0


def should_recharge(balance: float, threshold: float) -> bool:
    return balance <= threshold


class CreatorDelivery:
    def __init__(self, client: InfraiClient) -> None:
        self.client = client

    def process(self, request: DeliveryRequest) -> dict[str, Any]:
        package = f"{request.creator}/{request.asset_name}"
        recharge = should_recharge(request.balance, request.recharge_threshold)
        if recharge:
            self.client.configure_autorecharge(
                request.recharge_threshold,
                request.recharge_amount,
            )
        email = self.client.send_email(
            request.subscriber_email,
            f"Your {request.asset_name} is ready",
            f"The digital asset {package} is ready for delivery.",
        )
        return {"package": package, "recharged": recharge, "message_id": email["data"]["message_id"]}


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--recipient", required=True, help="subscriber email address")
    args = parser.parse_args(argv)

    client = InfraiClient.from_environment()
    balance = client.account_balance()["data"]
    request = DeliveryRequest(
        creator="studio-a",
        asset_name="episode-07.zip",
        subscriber_email=args.recipient,
        balance=float(balance["balance"]),
    )
    result = CreatorDelivery(client).process(request)
    print(result)


if __name__ == "__main__":
    main()
