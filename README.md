# Support Handoff Case Study

A reproducible Python demo of a customer support handoff policy. A booking-only request gets guidance without a confirmation. A request that combines booking and billing goes to a human with the original message intact. No live model, inbox, or booking provider is connected.

| Try this case | Expected behavior |
| --- | --- |
| Booking only | Return `booking_guidance` and `confirmed: false`. |
| Booking and a duplicate charge | Send the entire message to a person with reason `requires_operator`. |

[Decision logic](handoff.py) · [Test cases](cases.json) · [Expected and observed results](sample-results.json) · [Tests](test_handoff.py)

## Run it

Requires Python 3; no dependencies, account, model, credentials or network.

```sh
python -B handoff.py
python -B -m unittest -v
```

## Start here: a booking request with a billing problem

> Can I move my appointment? I was charged twice.  
> Please keep both issues together.

The sample classifier proposes **booking + billing**. The policy returns **human handoff**, the reason **requires_operator**, and the complete original message, including the line break. It does not claim the appointment moved or that a refund happened.

![Two customer support paths: an external booking service owns confirmation; ambiguous or sensitive requests go to a human.](workflow.svg)

## Decisions and trade-offs

| Decision | Why | How to check it here |
| --- | --- | --- |
| Separate intent classification from permission to act | A model can suggest a route; the booking provider alone can confirm an appointment. | The booking fixture explicitly returns `confirmed: false`. There is no booking execution path. |
| Route billing and mixed requests to a person | A plausible FAQ answer can hide the part that needs attention. | Compare the expected and observed billing-plus-booking payloads. |
| Preserve the original request | The operator should not have to ask the customer to start over. | Exact equality on handoff, including whitespace, line breaks and long inputs. |
| Hand off on invalid, unknown, uncertain or missing classification | It is better to create a review task than to invent a customer-facing answer. | Fixtures cover missing classifier output, unexpected fields and unknown intent. |

**Verified locally:** 8/8 fixed scenarios matched the full expected response; 4 test methods passed, including validation and preservation of long messages. This is a deterministic check of the policy, not an accuracy score for an AI model.

## My contribution and the limits of the proof

I defined when to answer, when to defer, and what context an operator needs. I kept booking confirmation outside the assistant and turned those decisions into acceptance criteria. This is a new, standalone reconstruction of the policy layer using fictional requests and **recorded-in-code classifier proposals**. It is not the original inbox or original application. No live messaging, booking, real customer outcomes, or time savings are claimed.

**Unverified failure mode:** if a classifier confidently misses a billing intent and supplies only a valid booking label, this policy cannot recover that missing intent. Before a live pilot I would evaluate that miss rate on a reviewed set of mixed requests, verify operator routing in the original inbox with fictional inputs, and keep human review for uncertain or sensitive cases. Do not send sensitive messages to this demonstration.
