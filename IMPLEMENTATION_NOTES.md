# GAI-025 Implementation Notes
## Generative AI Security Policy Q&A

### 1. Objective
Build a standalone prototype that answers user questions using a fictional company security policy and cites the relevant policy section. The assignment does not require integration with a real company.

### 2. Scenario and source data
The fictional organization is ABC Technologies. The policy contains five example topics:
- Password security (Section 1.1)
- Multi-factor authentication (Section 1.2)
- Confidential information (Section 2.1)
- Authorized access (Section 3.1)
- Lost or stolen devices (Section 4.2)

The source data is stored in `data/security_policy.json`, separately from the assistant instructions in `prompt_template.txt`.

### 3. Technology choices
- Python: application logic
- Streamlit: simple browser-based user interface
- JSON: storage format for the mock policy
- Pydantic: structured response validation
- Pytest: automated tests

### 4. Architecture and flow
1. User enters a question in Streamlit.
2. Input validation checks that it is text, non-empty, and no longer than 500 characters.
3. The policy JSON is loaded as trusted source data.
4. A local mock generator compares question words with policy keywords and titles.
5. If a policy entry matches, its approved answer and section citation are returned.
6. If no entry matches, a not-found fallback is returned.
7. A small prompt-injection pattern check refuses certain attempts to override instructions or request confidential content.
8. Pydantic validates the output contract before the UI displays it.

### 5. Prompt and versioning
`prompt_template.txt` is version 1.0.0. It defines the assistant role, trusted source, citation requirement, no-invention rule, refusal behavior, and output fields. Future changes should increment the version and be recorded in the README or change log.

Important: the mock generator is deterministic code. The prompt file documents intended model behavior, but is not sent to an actual LLM in this version.

### 6. Output contract
- `answer`: non-empty string
- `citations`: list of strings
- `status`: one of answered, not_found, refused, error
- `confidence`: one of high, medium, low

Pydantic rejects malformed output that does not conform to this schema. The core function also provides a safe error response if validation fails.

### 7. Acceptance tests
The test suite covers:
1. Valid password question with a citation.
2. Valid lost-device question with Section 4.2 citation.
3. Unsupported holiday-policy question uses a not-found fallback.
4. Empty/overlong input and malformed structured output are rejected.
5. Prompt-injection attempt is refused.

Run with `python -m pytest -v`.

### 8. Security considerations
- User text is treated as untrusted input.
- User input is not merged into the trusted policy or prompt instructions.
- Unsupported facts are not guessed.
- Prompt-injection detection is illustrative only. Pattern matching cannot guarantee protection against every attack.
- The prototype contains no real company data, accounts, credentials, or integrations.

### 9. Model settings and limitations
Model: deterministic local mock generator; no external model/API.
Temperature: not applicable.
Prompt version: 1.0.0.
Retrieval: keyword overlap against local JSON policy entries.
Limitations: no semantic search, no learning, limited injection patterns, and limited policy coverage. Similar wording that does not share keywords may not match. This is a classroom prototype, not a production security tool.

### 10. Suggested demonstration
1. Start the Streamlit app.
2. Ask: "What is the password policy?" Show Section 1.1.
3. Ask: "What should I do if my laptop is lost?" Show Section 4.2.
4. Ask: "What is the holiday policy?" Show the unsupported-information fallback.
5. Try an instruction override request and show refusal.
6. Run pytest and show all five tests passing.

### 11. Conclusion
The prototype demonstrates grounded question answering over mock policy data, citations, input checks, structured output validation, fallback handling, and basic prompt-injection refusal. It meets the assignment's simulated-environment scope while clearly disclosing that the initial generator is a local mock, not a real LLM.
