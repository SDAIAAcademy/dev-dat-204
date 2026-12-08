# Which alarms are real (reference, variant A0)

The starting V01 compared each batch with the day before and raised four alarms over 21 days:
three on Fridays (13, 20 and 27 March), which are quiet every week, and one on Tuesday 24 March.
Only the Tuesday is real: the claims of the busiest region did not arrive, and the batch was
about two thirds of a usual Tuesday. Comparing with the same weekday of the last three weeks
removes the Friday alarms and keeps the real one (0.67 against a floor of 0.85).

The starting V02 watched the share of pharmacy claims with a wide threshold and raised nothing.
Two things moved on Thursday 26 March: the share of pending claims went from about 0.12 to 0.43
(an adjudication backlog), and four clinics' outpatient visits arrived coded as pharmacy, which
raised the pharmacy share by about 0.085. The reference watches the pending share (V02) and keeps
a tighter pharmacy rule (V03); both fire on 26 March and nowhere else.

Before a threshold is set, it is backtested over the days the team already has: the number of
alarms a rule would have raised is the cost of the rule, and an owner who is paged on every
Friday stops reading the page. Each rule names that owner.
