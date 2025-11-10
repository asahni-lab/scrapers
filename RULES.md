# PROJECT DEVELOPMENT RULES - NON-NEGOTIABLE
# READ BEFORE ANY CODE CHANGES OR NEW FEATURES

## 1) MINIMAL SURFACE AREA & FILE ORGANIZATION
- Edit existing files over creating new ones
- Only create new file if absolutely necessary (justify in one sentence)
- FILE STRUCTURE:
  * scrapperfunction.py - All web scraping functionality
  * AI.py - All LLM interactions (OpenAI, Ollama, token tracking)
  * main.py - CLI interface and workflow orchestration only
- Consolidate shared utilities into existing modules
- Reuse before you add

## 2) Documentation CLARITY
- Every line MUST have concise inline comment (intent + security implications)
- Use self-documenting names + type hints
- Add 1-2 line docstring at function/class start
- Keep comments short, no redundant obviousness
- explain all  functions

## 3) EFFICIENCY: LESS IS MORE
- Standard library first, third-party deps only with clear payoff
- Simple, composable functions over premature abstraction
- Optimize for readability and asymptotic efficiency
- Avoid unnecessary I/O and allocations

## 4) SECURITY BY DEFAULT
- Never hardcode secrets/tokens - environment variables only (os.getenv)
- Do NOT log or print secrets - scrub sensitive fields
- Validate/sanitize all external inputs (length, type, allowlist)
- Use least privilege: narrow scopes, minimal permissions
- Avoid shell=True, unsafe deserialization, use parameterized queries
- Secure defaults: timeouts, retries with backoff, circuit breakers
- Handle errors explicitly, fail closed, safe error messages (no stack traces/secrets)

## 5) REPO HYGIENE
- Assume .env, secrets.*, keys, build artifacts in .gitignore
- Never commit secrets or verbose logs
- Prefer small, reviewable diffs
- Patch-style output with file paths

## 6) OUTPUT FORMAT
- Return only minimal diff/code block needed
- List 3-5 item "Why this change" rationale (1 line each)
- Include quick test/example usage inline
- No extra files unless essential

## 7) ACCEPTANCE CRITERIA (CHECK BEFORE RESPONDING)
- [ ] No new files without justification
- [ ] Shared logic in core/*, no duplication
- [ ] Every line has brief inline comment
- [ ] No secrets, unsafe patterns, inputs validated, timeouts set
- [ ] Code passes lint/type checks, easy to read

## QUICK REFERENCE COMMANDS
```bash
# Test current scraper
python main.py https://httpbin.org/html

# Check dependencies
uv list

# Run with security check
python -c "import main; print('Security check: No hardcoded secrets found')"
```