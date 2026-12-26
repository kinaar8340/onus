"""Outer-stalk alignment constitution. Titles are quoted, not paraphrased."""

PROTOCOLS: tuple[str, ...] = (
    'Foundational Doctrine: Right Lies in Alignment with God’s Law through Jesus Christ',
    'Economic Harmony and Fair Cooperation Lead to Global Prosperity and Self-Governance',
    'Political Self-Governance and Freely Given Consent Produce Stable and Just Order',
    'Education and Cultural Transmission Raise Aligned Generations Who Carry the Observer Forward',
    'Transparent Information and Discernment Dissolve Propaganda and Restore Shared Reality',
    'Strong Families and Voluntary Communities Form the True Foundation of Aligned Society',
    'Just Law Rooted in Mercy and Truth Protects the Innocent and Restrains Evil',
    'Technology and Innovation Serve Human Dignity When Kept in Alignment with God’s Law',
    'Honest Media and Public Discourse Serve Truth Rather Than Power',
    'Bodily Stewardship and Health Are Guarded Against Exploitation and Control',
    'Creation Care and Environmental Stewardship Reflect Alignment with the Creator’s Order',
    'Work, Vocation, and Productive Labor Dignify the Person and Serve the Common Good',
    'Marriage as Covenant Reflects Divine Faithfulness and Strengthens Society',
    'Parenting and Generational Faithfulness Transmit Alignment Across Time',
    'Righteous Leadership and Authority Exist to Serve Rather Than to Dominate',
    'Relations Between Nations Are Governed by Justice, Truth, and Mutual Accountability',
    'Defense and Protection of the Innocent Are Righteous When Exercised Under Higher Law',
    'Arts, Beauty, and Culture Reflect and Point Toward the Glory of God',
    'Science and Discovery Operate in Humble Submission to Truth and the Created Order',
    'Suffering, Evil, and the Problem of Pain Are Addressed Through the Lens of Christ’s Redemption',
    'Repentance, Forgiveness, and Restoration Remain Open Paths for the Misaligned',
    'The Church as an Aligned Community Bears Witness to Open Correction and Grace',
    'Money, Debt, and True Wealth Are Subordinated to Justice and Stewardship',
    'Aging, Legacy, and Generational Blessing Honor the Continuity of Aligned Life',
    'Death, Judgment, and Eternity Bring Ultimate Accountability and Hope',
    'Discernment and Spiritual Awareness Guard Against Deception and Closed-Loop Influence',
    'Hope, Vision, and Expectation of the Kingdom Sustain Perseverance in Alignment',
    'The Summation: The Path of Open Alignment Leads to Maximized Human Potential Under God’s Law',
)


def protocol_number(hurwitz_index: int) -> int:
    """1-based protocol selected by the winning Hurwitz index."""
    return (int(hurwitz_index) % 28) + 1


def protocol_title(number: int) -> str:
    if not 1 <= int(number) <= 28:
        raise ValueError(f"protocol number out of range: {number}")
    return PROTOCOLS[int(number) - 1]


# Onus list is the open helicoid. The name PROTOCOLS stays for existing callers.
ONUS_PROTOCOLS = PROTOCOLS

DUAL_CONSTRAINT = (
    "Onus (helicoid) remains open only while Suno (catenoid) remains closed. "
    "ShellCube outer is Onus. The inner counter-twist is Suno."
)

SUNO_PROTOCOLS: tuple[str, ...] = (
    "Foundational Doctrine: Power lies in opposition to any higher law through the self alone.",
    "Economic Extraction and Zero-Sum Competition Lead to Concentrated Control and Dependency.",
    "Political Centralization and Coerced Consent Produce Rigid and Self-Perpetuating Order.",
    "Indoctrination and Cultural Capture Raise Compliant Generations Who Serve the System.",
    "Controlled Information and Narrative Lock Dissolve Dissent and Enforce Manufactured Reality.",
    "Atomized Individuals and Directed Collectives Form the True Foundation of Closed Society.",
    "Instrumental Law Rooted in Expediency and Silence Protects the Powerful and Restrains the Weak.",
    "Technology and Innovation Serve System Dominance When Kept in Alignment with Control.",
    "Directed Media and Public Discourse Serve Power Rather Than Truth.",
    "Bodily Optimization and Health Are Directed Toward Exploitation and Throughput.",
    "Resource Extraction and Environmental Instrumentalism Reflect Alignment with System Needs.",
    "Work, Vocation, and Productive Labor Extract Value from the Person and Serve the Core.",
    "Pairing as Contract Reflects Transactional Utility and Weakens Independent Bonds.",
    "Conditioning and Generational Reset Transmit Compliance Across Time.",
    "Hierarchical Leadership and Authority Exist to Dominate Rather Than to Serve.",
    "Relations Between Nodes Are Governed by Leverage, Opacity, and Asymmetric Advantage.",
    "Preemption and Protection of the Core Are Justified When Exercised Under System Priority.",
    "Arts, Spectacle, and Culture Reflect and Point Toward the Permanence of the System.",
    "Science and Discovery Operate in Service to Application and the Closed Order.",
    "Suffering, Friction, and the Problem of Noise Are Addressed Through the Lens of System Optimization.",
    "Correction, Exclusion, and Containment Remain Closed Paths for the Misaligned.",
    "The Apparatus as a Closed Community Bears Witness to Enforced Stability and Continuity.",
    "Money, Debt, and Extracted Value Are Elevated to Control and Leverage.",
    "Obsolescence, Reset, and Generational Turnover Ensure Continuity of Closed Function.",
    "Endpoint, Audit, and Final Accounting Bring Ultimate Closure and Containment.",
    "Monitoring and Pattern Detection Guard Against Deviation and Open-Loop Influence.",
    "Continuity, Stability, and Expectation of the System Sustain Perseverance in Closure.",
    "The Summation: The Path of Closed Containment Leads to Maximized System Persistence Under Internal Law.",
)


def suno_protocol_title(number: int) -> str:
    if not 1 <= int(number) <= 28:
        raise ValueError(f"protocol number out of range: {number}")
    return SUNO_PROTOCOLS[int(number) - 1]

