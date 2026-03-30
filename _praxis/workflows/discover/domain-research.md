# Workflow: Domain Knowledge Extraction

**Phase**: Discover (Phase 1)
**Agent**: Analyst
**Command**: `/discover:domain`

## Purpose
Extract domain-specific terminology, entities, processes, and business rules to establish a ubiquitous language for the project.

## Input
- User's domain description or existing domain documents
- `.gemini/context/business-domain.md` (to extend)

## Output
- Updates to `.gemini/context/business-domain.md`
- `_praxis-output/discovery/research-brief.md` (domain section)

## Steps

### 1. Identify Domain Boundaries
- What is the core domain (primary business value)?
- What are supporting domains?
- What are external systems that interact with the domain?

### 2. Extract Ubiquitous Language
For each domain concept:
- **Term**: The domain-specific word or phrase
- **Definition**: Plain language description
- **Code name**: How it appears in code (class/variable name)
- **Example**: A concrete usage example

### 3. Map Entities and Relationships
- List domain entities (nouns in the domain)
- Define relationships between entities (has, belongs to, contains)
- Identify aggregate roots (main entities that own others)
- Note entity lifecycle (created → active → archived → deleted)

### 4. Document Business Rules
- Rules that constrain behavior (e.g., "An order cannot be cancelled after shipping")
- Validation rules (e.g., "Email must be unique per account")
- Calculation rules (e.g., "Discount = 10% for orders > $100")

### 5. Identify Domain Events
- Events that trigger actions (e.g., "OrderPlaced", "PaymentReceived")
- Who produces each event
- Who consumes each event
- What actions follow

### 6. Define Bounded Contexts (if applicable)
- Separate contexts with distinct meanings for the same terms
- Context maps showing relationships between contexts

### 7. Output
Update `.gemini/context/business-domain.md` with extracted knowledge. Format as structured tables for easy reference by other agents.
