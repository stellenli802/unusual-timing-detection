# MODEL_SPEC.md

## Primary research question
Can item-level response times identify when a participant transitions into fast, potentially low-validity responding within an EMA burst?

## Current scope
- Completed surveys only for the first model
- Fast responding is the primary low-validity behavior of interest
- Skipped surveys are treated separately as adherence
- Each burst is treated as a separate sequence
- Participant-level characteristics may be shared across bursts

## Unit of analysis
Item-level survey response within a burst.

## Main variables
- participant ID
- burst index
- survey ID
- item ID
- timestamp
- response time
- response type / choice
- completion flag

## Primary output
Probability or state estimate representing whether an item/survey response is likely valid.

## Open questions
- Exact change-point/state model
- How participant-level sharing should be parameterized
- How validity thresholds should be defined
- How to generalize across survey structures