# Adaptive Taxonomy Mapper

## Overview
This project implements a prototype inference engine that maps noisy user-provided tags and story descriptions to a predefined internal fiction taxonomy. The system prioritizes story context over user tags, enforces strict taxonomy boundaries, and honestly flags content that does not fit any category as UNMAPPED.

## Design Principles
1. Context Wins: Story content is the primary signal for classification. User tags are treated as unreliable and cannot override strong contextual cues in the story.
2. Honesty Rule: If the story describes non-fiction or instructional content, the system returns UNMAPPED instead of forcing an incorrect classification.
3. Strict Hierarchy: All outputs are restricted to sub-genres defined in the provided taxonomy JSON. Parent categories and invented labels are never returned.

## Approach
The mapper uses deterministic, rule-based logic to classify stories based on high-signal narrative cues such as setting, conflict type, and thematic elements. This ensures predictable behavior and prevents hallucinated categories.

An external LLM API is used only to generate short, human-readable reasoning for each classification. The model does not make classification decisions and cannot influence the selected label.

## Output
For each input case, the system produces:
- result: The selected sub-genre or UNMAPPED
- reasoning: A brief justification for the decision

A complete reasoning log for all test cases is saved to `reasoning_log.json`.

## System Design Considerations

### Scaling to Large Taxonomies
For a taxonomy with thousands of categories, deterministic rules can be replaced or augmented with embedding-based similarity search. Incoming stories can be embedded and matched against an indexed taxonomy to retrieve a small set of candidate categories before final validation.

### Cost Optimization
To process large volumes of stories efficiently, LLM usage should be minimized. High-confidence cases can be handled deterministically, while only ambiguous cases are sent to the model. Additional optimizations include caching results, batching requests, and using smaller models for simple tasks.

### Preventing Hallucinations
All classification outputs are validated against the taxonomy JSON. Any label not present in the predefined list is rejected and marked as UNMAPPED. Final authority over label selection always remains in deterministic code.

## Files
- mapper.py: Main classification logic
- taxonomy.json: Internal fiction taxonomy
- test_cases.json: Golden test set
- reasoning_log.json: Generated reasoning output
- README.md: Project documentation

## Notes
The system is designed to emphasize correctness, transparency, and scalability while avoiding over-reliance on generative models. This ensures high-precision mappings suitable for real-world recommendation systems.
