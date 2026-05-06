from dataclasses import dataclass
from app.engine.scorer import Scores

# CALIBRATION TARGET — review after first 30 real user assessments
SSS_LOW  = 0.25
SSS_MED  = 0.45
SSS_HIGH = 0.65
EVS_LOW  = 0.35
EVS_MED  = 0.45
DCS_LOW  = 0.30
DCS_MED  = 0.50

@dataclass
class GrowthState:
    number: int
    label: str
    description: str
    colour: str  # Used by templates for conditional styling

def classify_state(scores: Scores) -> GrowthState:
    """
    Determines the growth state (1-5).
    Conditions are evaluated in a specific priority order.
    """

    # CONDITION 1 — State 5 (check first, always)
    # Only trigger if there's actually some data indicating a risk (e.g. ad spend)
    if scores.signal_strength < SSS_MED and scores.economic_viability < EVS_LOW and scores.data_confidence > 0:
        return GrowthState(
            number=5,
            label='Premature Scaling Risk',
            description='You are showing signs of scaling before your fundamentals support it.',
            colour='red'
        )

    # CONDITION 2 — State 1
    if scores.signal_strength < SSS_LOW and scores.data_confidence < DCS_LOW:
        return GrowthState(
            number=1,
            label='No Signal',
            description='There is not yet enough evidence that people want this product.',
            colour='gray'
        )

    # CONDITION 3 — State 2
    if scores.signal_strength < SSS_MED or scores.data_confidence < DCS_LOW:
        return GrowthState(
            number=2,
            label='Weak Signal',
            description='There are early indicators of traction but the signal is not yet clear enough to act on.',
            colour='blue'
        )

    # CONDITION 4 — State 3
    if scores.signal_strength >= SSS_HIGH and scores.economic_viability < EVS_MED:
        return GrowthState(
            number=3,
            label='Strong Signal, Unproven Economics',
            description='People want your product but the unit economics are not yet ready to support paid acquisition.',
            colour='orange'
        )

    # CONDITION 5 — State 4
    if (scores.signal_strength >= SSS_MED and 
        scores.economic_viability >= EVS_MED and 
        scores.data_confidence >= DCS_MED):
        return GrowthState(
            number=4,
            label='Validated and Ready to Scale',
            description='Your signal and economics support a structured paid acquisition experiment.',
            colour='green'
        )

    # DEFAULT (catch-all)
    return GrowthState(
        number=2,
        label='Weak Signal',
        description='Mixed signals — focus on improving data quality and conversion rates before spending on ads.',
        colour='blue'
    )
