# Decisions on the producer's two changes (reference, variant A0)

## change-a

Two changes: an optional property claims.referral_id (property_added_optional) and a latency
promise tightened from 1 day to 16 hours (sla_tightened). Both are compatible: no consumer reads
the new field yet, and a shorter latency only helps the payment run. Compatible changes need a
MINOR step, so the branch moves the version from 1.1.0 to 1.2.0; the first CI run failed because
the producer had left the version at 1.1.0.

## change-b

The workflow rejects it: claims.amount_allowed and claims.amount_billed change from number to
string (type_changed), and claims.dx_code becomes required (required_tightened). The actuarial
pack and the payment tables sum the amounts as numbers, so text amounts break their totals; a
required dx_code would reject the claims of providers that cannot send one today, so whole
claims would be lost instead of flagged. A new version 1.2.0 hides the break, since it says
compatible.

Without breaking anyone. Expand: add amount_billed_text and amount_allowed_text as optional
properties in a MINOR version and keep the numbers. Migrate: consumers that want the text move
to the new fields, one at a time. Contract: only when every consumer has moved does the
producer propose a MAJOR version (2.0.0) that removes the old fields, agreed with each consumer
first. dx_code stays optional; its
completeness is watched by a quality rule with a threshold (R05) until the providers can send it.

## compat_rules.yml

Breaking now: removed fields and tables, type changes, a field made required, optional or
unique, a new required field, a changed classification, a weaker service level, a removed service level or
quality rule. Each one makes a consumer's query, load or plan fail without the consumer
changing anything. Compatible: optional additions and stronger promises. The
producer proposes the change; the consumer representative reviews it; the workflow, not either
of them, decides whether it may merge.
