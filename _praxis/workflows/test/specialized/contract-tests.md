# Workflow: Contract Tests

**Phase**: Test (Phase 8)
**Agent**: Test Engineer
**Command**: `/test:contract`

## Purpose
Generate consumer-driven contract tests between services using the Pact pattern, ensuring API contracts are maintained across changes.

## Input
- `_praxis-output/architecture/architecture.md` (API contracts)
- Source code (API endpoints)

## Output
- Contract test files in test directories
- Pact contract files (JSON)

## Steps

### 1. Identify Contracts
From the architecture, list all API contracts between:
- Frontend → Backend
- Service → Service
- Service → External API

### 2. Generate Consumer Tests
For each consumer:
- Define expected interactions (method, path, request body, response)
- Generate Pact consumer test that:
  - Sets up expected interaction with mock provider
  - Makes the API call
  - Verifies the response matches expectations
  - Generates a pact contract file

### 3. Generate Provider Tests
For each provider:
- Load the pact contract from the consumer
- Verify the provider implementation satisfies the contract
- Set up required provider states (test data)

### 4. Breaking Change Detection
- Compare new contracts with existing ones
- Flag breaking changes:
  - Removed fields
  - Changed types
  - Removed endpoints
  - Changed response codes
- Non-breaking changes are OK:
  - Added optional fields
  - Added new endpoints

### 5. Output
- Consumer tests in consumer test directory
- Provider tests in provider test directory
- Contract files in shared location
