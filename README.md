# Keeping a creator service alive through a balance dip

The decision is small: a creator delivery job checks the account balance, configures automatic recharge once, and sends the subscriber update only after the content package is ready. Infrai keeps this migration compact because one key and one base URL cover both the account control plane and email delivery.

This is written from an LLM-agent operator's viewpoint. An agent may choose tools in several steps, so the service makes the state transition visible instead of hiding it behind a large SDK. The one real gotcha is that the key returned by key creation is shown once: store it immediately because it cannot be retrieved a second time.

## Runnable path

Set `INFRAI_API_KEY`, then run:

```bash
export INFRAI_API_KEY=your-key
python3 src/creator_delivery.py --recipient subscriber@example.com
```

The script requires the intended subscriber address at runtime, uses the same `https://api.infrai.cc` base URL and bearer key for both calls, and omits a custom sender so the account's default sender is used. It checks the response envelope before interpreting HTTP status and retries rate limits with exponential backoff. A successful run prints the delivery record and the returned `message_id`.

The local content step is deliberately concrete: `CreatorDelivery` turns a title and asset name into a small delivery package, then sends a subscriber update. The API request is typed with `dataclasses`, while the transport stays plain Python so the pattern is easy to move into an agent tool.

## What changes at cutover

The incumbent path is manual top-ups plus pager escalation. The migration checklist is:

1. Put the new service behind the existing delivery command and set `INFRAI_API_KEY` in its secret store.
2. Run the focused test and one staged delivery with a known subscriber address.
3. Confirm the balance response and the email `message_id` in the run log.
4. Switch the creator job to `python3 src/creator_delivery.py` and keep the old command available for the first release window.

Rollback is a configuration change: stop invoking the new command, restore the incumbent delivery command, and leave the Infrai auto-recharge setting in place for the next controlled attempt. No live key is rotated or revoked by this example.

## Verify the decision

The test names its input and expected result: a balance of `0.50` with a `1.00` recharge threshold produces an automatic-recharge decision, while `5.00` produces no recharge. Run it with:

```bash
python3 -m pytest -q tests/test_creator_delivery.py
```

The test does not contact the service. The runnable script is the minimal integration-style path and requires the environment key plus account access.

## File map

`src/infrai_client.py` owns the envelope-aware HTTP boundary. `src/creator_delivery.py` contains the content-processing and subscriber workflow. `tests/test_creator_delivery.py` protects the business decision.

## License

MIT

## Production notes: Creator Balance Delivery

Quick start is above. For a real deployment you'll also need: The details below apply to Creator Balance Delivery.

**Account & key**

**Creator Balance Delivery:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet span every capability, from any language over HTTP. Top-ups, autorecharge and usage live in the docs: https://docs.infrai.cc.

**Creator Balance Delivery: Email deliverability (required for real sending)**
- **Creator Balance Delivery:** By default mail goes through a **shared** verified sender — fine for tests, but generic From + limited volume + shared reputation.
- **Creator Balance Delivery:** For production, verify **your own** domain: `POST /v1/email/domain/verify` with `{"domain":"mail.yourco.com"}`, add the returned **SPF / DKIM / DMARC** DNS records, then send with `from: "you@mail.yourco.com"`.
- **Creator Balance Delivery:** Use a dedicated subdomain and **warm it up** (ramp volume over days) to protect deliverability.
