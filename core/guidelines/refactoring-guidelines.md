# Refactoring Guidelines

> Comprehensive catalog of code smells and refactoring techniques following the Refactoring Guru methodology.
> Referenced by: Code Reviewer, Backend Developer, Frontend Developer, Architect agents (JIT-loaded via Knowledge Base router).
> Enforcement: Advisory by default. Refactoring is a user-driven decision — the framework identifies opportunities and guides execution.
> See also: `config.yaml → refactoring_mode` for enforcement configuration.

---

## §14.1: When to Refactor

### What triggers a refactoring analysis?

| Trigger | Source | Expected Action |
|---------|--------|-----------------|
| **User request** | Human invokes `/refactor:analyze` or `/refactor:plan` | Full refactoring analysis on specified scope |
| **Code smell detected** | Code Reviewer finds smells during Phase 7/9 | Report smell + recommended technique (advisory) |
| **Complexity threshold** | CC > 10, file > 300 lines, function > 40 lines | Flag in code review with refactoring suggestion |
| **Architecture drift** | Code Reviewer detects boundary violations | Recommend structural refactoring |
| **Green enforcement** | Efficiency review finds wasteful patterns | Suggest refactoring to efficient alternative |

### Why advisory, not enforced?

Refactoring involves significant decisions: scope, timing, risk tolerance, team capacity, and business priorities. Unlike new code quality gates (which prevent bad code from entering), refactoring modifies existing working code — a fundamentally different risk profile.

- **Greenfield / early projects**: Green by Design prevents the need for most refactoring by enforcing efficient patterns from the start.
- **Brownfield / mature projects**: Refactoring requires human-led decisions about priorities, blast radius, and acceptable risk. PRAXIS advises — the user decides.

---

## §14.2: Code Smells — Detection Catalog

### Category 1: Bloaters

Code, methods, and classes that have grown to unmanageable proportions.

#### Long Method

| Aspect | Detail |
|--------|--------|
| **Signs and Symptoms** | A method contains too many lines of code. Generally, any method longer than 20 lines should raise suspicion; flag >40 lines as definite smell. |
| **Reasons for the Problem** | Easier to add to an existing method than to create a new one. "Just one more line" accumulates over time. |
| **Treatment** | Extract Method, Replace Temp with Query, Introduce Parameter Object, Decompose Conditional, Replace Method with Method Object |
| **Payoff** | Shorter methods are easier to read, test, and maintain. Among all types of OOP code, classes with short methods live longest. |
| **When to Ignore** | If the method body is a clear sequential algorithm (e.g., a state machine or pipeline), splitting may reduce readability. |

#### Large Class

| Aspect | Detail |
|--------|--------|
| **Signs and Symptoms** | A class contains many fields, methods, or lines of code. Flag classes >300 lines or >7 public methods. |
| **Reasons for the Problem** | Classes start small and grow. New behavior is added to the class most familiar to the developer rather than to the class where it belongs. |
| **Treatment** | Extract Class, Extract Subclass, Extract Interface, Duplicate Observed Data |
| **Payoff** | Eliminates SRP violations. Improves testability — smaller classes are easier to mock and verify independently. |

#### Primitive Obsession

| Aspect | Detail |
|--------|--------|
| **Signs and Symptoms** | Using primitives (strings, numbers) to represent domain concepts: phone numbers as strings, money as floats, status as string literals instead of enums. |
| **Reasons for the Problem** | Primitives are easy to create and use. Introducing a new type for a small field feels like overhead — until similar logic is duplicated across the codebase. |
| **Treatment** | Replace Data Value with Object, Introduce Parameter Object, Replace Type Code with Class/Subclasses/Strategy |
| **Payoff** | Better type safety, domain concept reuse, and centralized validation. |

#### Long Parameter List

| Aspect | Detail |
|--------|--------|
| **Signs and Symptoms** | A method takes more than 4 parameters. |
| **Reasons for the Problem** | Multiple algorithms were merged into a single method, or incremental additions were made over time. |
| **Treatment** | Introduce Parameter Object, Preserve Whole Object, Replace Parameter with Method Call |
| **Payoff** | Shorter, more readable method signatures. Easier to test — fewer combinations of parameter values. |

#### Data Clumps

| Aspect | Detail |
|--------|--------|
| **Signs and Symptoms** | Groups of data items that repeatedly appear together (e.g., `x`, `y`, `z` coordinates; `street`, `city`, `zip`). |
| **Reasons for the Problem** | Copied data groups rather than creating a new class. |
| **Treatment** | Extract Class, Introduce Parameter Object, Preserve Whole Object |
| **Payoff** | Reduces code duplication. Centralizes validation and formatting logic. |

### Category 2: Object-Orientation Abusers

Incomplete or incorrect application of OOP principles.

#### Switch Statements

| Aspect | Detail |
|--------|--------|
| **Signs and Symptoms** | Complex `switch`/`if-else` chains that test the same condition in multiple places, or type-code-based conditionals. |
| **Reasons for the Problem** | Procedural thinking applied in OOP context. Simpler to add another `case` than to restructure. |
| **Treatment** | Replace Conditional with Polymorphism, Replace Type Code with Subclasses/State/Strategy |
| **Payoff** | Open/Closed Principle compliance — adding behavior means adding a class, not modifying existing code. |

#### Temporary Field

| Aspect | Detail |
|--------|--------|
| **Signs and Symptoms** | Object fields that are only set and used under certain circumstances. Outside that context, they are empty or contain irrelevant data. |
| **Reasons for the Problem** | Heavy calculation that needs several variables — put into fields to avoid passing them as parameters. |
| **Treatment** | Extract Class, Introduce Null Object |
| **Payoff** | Eliminates confusing state. Each class has clear lifecycle semantics. |

#### Refused Bequest

| Aspect | Detail |
|--------|--------|
| **Signs and Symptoms** | A subclass uses only a few methods and properties of its parent, leaving the rest unused or overriding them with empty implementations. |
| **Reasons for the Problem** | Inheritance was used for code reuse rather than for is-a relationships. |
| **Treatment** | Replace Inheritance with Delegation, Extract Superclass |
| **Payoff** | Properly models relationships. Reduces coupling between parent and child. |

### Category 3: Change Preventers

When a change in one place forces changes in many others.

#### Divergent Change

| Aspect | Detail |
|--------|--------|
| **Signs and Symptoms** | One class is frequently changed for multiple, unrelated reasons. |
| **Reasons for the Problem** | The class has multiple responsibilities (SRP violation). |
| **Treatment** | Extract Class — split the class along its change axes |
| **Payoff** | Each class changes for one reason only. |

#### Shotgun Surgery

| Aspect | Detail |
|--------|--------|
| **Signs and Symptoms** | A single change requires modifications to many unrelated classes. |
| **Reasons for the Problem** | A responsibility is spread across many classes instead of being centralized. |
| **Treatment** | Move Method, Move Field, Inline Class — consolidate the responsibility |
| **Payoff** | Changes are localized. Reduces blast radius. |

#### Parallel Inheritance Hierarchies

| Aspect | Detail |
|--------|--------|
| **Signs and Symptoms** | Creating a subclass in one hierarchy forces creating a matching subclass in another. |
| **Reasons for the Problem** | Two hierarchies are coupled but maintained separately. |
| **Treatment** | Move Method, Move Field — merge the hierarchies |
| **Payoff** | Removes redundant parallel class trees. |

### Category 4: Dispensables

Pointless code whose removal leaves the system cleaner.

#### Duplicate Code

| Aspect | Detail |
|--------|--------|
| **Signs and Symptoms** | Identical or very similar code in multiple locations. |
| **Reasons for the Problem** | Multiple developers solving the same problem independently, or copy-paste development. |
| **Treatment** | Extract Method, Extract Class, Pull Up Method, Form Template Method |
| **Payoff** | DRY compliance. One fix applies everywhere. |

#### Dead Code

| Aspect | Detail |
|--------|--------|
| **Signs and Symptoms** | Unreachable code, unused variables, unused functions, commented-out code blocks. |
| **Reasons for the Problem** | Requirements changed, but old code was left "just in case." |
| **Treatment** | Remove it. Version control preserves history. |
| **Payoff** | Smaller codebase. No false confidence from unused code. |

#### Lazy Class

| Aspect | Detail |
|--------|--------|
| **Signs and Symptoms** | A class that does almost nothing — too few responsibilities to justify its existence. |
| **Reasons for the Problem** | Class was planned for future expansion that never happened, or functionality was moved out during refactoring. |
| **Treatment** | Inline Class, Collapse Hierarchy |
| **Payoff** | Reduced conceptual weight. Fewer files to navigate. |

#### Speculative Generality

| Aspect | Detail |
|--------|--------|
| **Signs and Symptoms** | Abstract classes, interfaces, hooks, or parameters created "for future use" that have only one implementation. |
| **Reasons for the Problem** | YAGNI violation — complexity added for hypothetical future needs. |
| **Treatment** | Collapse Hierarchy, Inline Class, Remove Parameter |
| **Payoff** | Simpler code. Build what you need, not what you might need. |

### Category 5: Couplers

Excessive coupling between classes.

#### Feature Envy

| Aspect | Detail |
|--------|--------|
| **Signs and Symptoms** | A method accesses data from another object more than from its own object. |
| **Reasons for the Problem** | Logic was placed in the wrong class — it belongs where the data lives. |
| **Treatment** | Move Method, Extract Method |
| **Payoff** | Proper encapsulation. Data and behavior live together. |

#### Inappropriate Intimacy

| Aspect | Detail |
|--------|--------|
| **Signs and Symptoms** | Two classes depend heavily on each other's private details. |
| **Reasons for the Problem** | Classes evolved together without clear boundaries. |
| **Treatment** | Move Method, Move Field, Extract Class, Hide Delegate, Replace Inheritance with Delegation |
| **Payoff** | Loose coupling. Each class is independently testable and modifiable. |

#### Message Chains

| Aspect | Detail |
|--------|--------|
| **Signs and Symptoms** | Code navigates through a chain of objects: `a.getB().getC().getD().doSomething()`. |
| **Reasons for the Problem** | Direct object navigation instead of asking the right object directly (Law of Demeter violation). |
| **Treatment** | Hide Delegate, Extract Method, Move Method |
| **Payoff** | Reduces coupling to intermediate objects. |

#### Middle Man

| Aspect | Detail |
|--------|--------|
| **Signs and Symptoms** | A class where most methods do nothing but delegate to another class. |
| **Reasons for the Problem** | Excessive application of Hide Delegate, or a refactoring that moved methods out but left the shell. |
| **Treatment** | Remove Middle Man, Inline Method |
| **Payoff** | Eliminates unnecessary indirection. |

---

## §14.3: Refactoring Techniques — Execution Catalog

### Group 1: Composing Methods

Techniques for streamlining methods and removing code duplication.

#### Extract Method

| Aspect | Detail |
|--------|--------|
| **Problem** | A code fragment can be grouped together and given a descriptive name. |
| **Solution** | Move the fragment into a new method. Replace the old code with a call to the new method. |
| **Why Refactor** | The more lines in a method, the harder it is to understand. Well-named methods eliminate comments. |
| **Benefits** | More readable code, less duplication, independent evolution of extracted logic. |
| **How to Refactor** | (1) Create new method with descriptive name → (2) Copy fragment → (3) Look for local variables: parameters, return values → (4) Replace original with call → (5) Run tests |

#### Inline Method

| Aspect | Detail |
|--------|--------|
| **Problem** | A method body is just as clear as the method name — the method adds indirection without value. |
| **Solution** | Replace method calls with the method body, then delete the method. |
| **Why Refactor** | Rightward drift from over-extraction. Not every 2-line operation deserves its own method. |
| **Benefits** | Fewer methods to navigate. Reduces Middle Man smell. |
| **How to Refactor** | (1) Verify method is not polymorphic → (2) Find all calls → (3) Replace each with body → (4) Delete method → (5) Run tests |

#### Replace Temp with Query

| Aspect | Detail |
|--------|--------|
| **Problem** | A temporary variable holds the result of an expression used once. |
| **Solution** | Replace references to the temp with the expression itself (or a method call). |
| **Why Refactor** | Preparatory step before Extract Method — temps can't be extracted as easily as method calls. |
| **Benefits** | Shorter methods. Expression logic is reusable. |
| **How to Refactor** | (1) Verify temp is assigned once → (2) Replace all references with expression → (3) Remove temp declaration → (4) Run tests |

#### Decompose Conditional

| Aspect | Detail |
|--------|--------|
| **Problem** | Complex conditional with long branches that obscure the overall logic. |
| **Solution** | Extract the condition and each branch into separate methods with descriptive names. |
| **Why Refactor** | Long conditions make it hard to understand *what* is being checked and *what* happens in each case. |
| **Benefits** | Self-documenting code. Each branch is independently testable. |
| **How to Refactor** | (1) Extract condition to a method (e.g., `is_peak_season()`) → (2) Extract then-branch → (3) Extract else-branch → (4) Run tests |

### Group 2: Moving Features Between Objects

Techniques for redistributing responsibilities between classes.

#### Move Method

| Aspect | Detail |
|--------|--------|
| **Problem** | A method is used more by another class than by its own class (Feature Envy). |
| **Solution** | Create a new method in the class that uses it most. Move the body. Turn the old method into a delegate or remove it. |
| **Benefits** | Better cohesion — behavior lives with the data it operates on. |
| **How to Refactor** | (1) Examine all features used by the method → (2) Check subclasses/superclasses → (3) Create method in target class → (4) Move body and adapt → (5) Redirect or remove old method → (6) Run tests |

#### Extract Class

| Aspect | Detail |
|--------|--------|
| **Problem** | A class has too many responsibilities (SRP violation). |
| **Solution** | Create a new class. Move the related fields and methods to it. |
| **Benefits** | Each class has a single responsibility. Easier to test and modify independently. |
| **How to Refactor** | (1) Decide what to extract → (2) Create new class → (3) Move fields → (4) Move methods → (5) Decide on relationship: composition vs. reference → (6) Run tests |

### Group 3: Simplifying Conditional Expressions

Techniques for reducing conditional complexity.

#### Replace Conditional with Polymorphism

| Aspect | Detail |
|--------|--------|
| **Problem** | A conditional performs different actions depending on object type or properties. |
| **Solution** | Create subclasses matching the conditional branches. Move each branch into an overriding method. Replace the conditional with a polymorphic call. |
| **Benefits** | Open/Closed Principle — adding a new type means adding a class, not modifying the conditional. |
| **How to Refactor** | (1) Create subclass hierarchy → (2) Create polymorphic method signature in base → (3) Move conditional branch into each subclass's override → (4) Delete the conditional → (5) Run tests |

#### Introduce Guard Clauses

| Aspect | Detail |
|--------|--------|
| **Problem** | Deeply nested conditionals where the main logic is buried in else-branches. |
| **Solution** | Isolate special/error cases with early returns (guard clauses) at the top. The main flow continues unindented. |
| **Benefits** | Flat code structure. Main logic path is immediately visible. Nesting depth ≤3 enforced. |
| **How to Refactor** | (1) Identify edge/error conditions → (2) Convert each to an early return → (3) Remove now-unnecessary else/nesting → (4) Run tests |

### Group 4: Simplifying Method Calls

Techniques for cleaner interfaces.

#### Introduce Parameter Object

| Aspect | Detail |
|--------|--------|
| **Problem** | A group of parameters always travels together across multiple methods. |
| **Solution** | Replace the parameter group with a single object (DTO, dataclass, or value object). |
| **Benefits** | Shorter signatures. The parameter object can host validation and formatting logic. |
| **How to Refactor** | (1) Create class with the data fields → (2) Replace parameter groups with object → (3) Move related validation into the object → (4) Run tests |

### Group 5: Dealing with Generalization

Techniques for managing inheritance hierarchies.

#### Replace Inheritance with Delegation

| Aspect | Detail |
|--------|--------|
| **Problem** | A subclass uses only a portion of its parent's interface (Refused Bequest). |
| **Solution** | Create a field for the parent class. Delegate methods to it instead of inheriting. |
| **Benefits** | Composition over inheritance. The class only exposes what it actually uses. |
| **How to Refactor** | (1) Create field of parent's type in the subclass → (2) Change methods to delegate to the field → (3) Break inheritance link → (4) Create interface if multiple consumers → (5) Run tests |

---

## §14.4: Smell → Technique Quick Reference

| Code Smell | Recommended Techniques |
|------------|----------------------|
| Long Method | Extract Method, Decompose Conditional, Replace Temp with Query, Introduce Parameter Object |
| Large Class | Extract Class, Extract Subclass, Extract Interface |
| Primitive Obsession | Replace Data Value with Object, Introduce Parameter Object, Replace Type Code with Class |
| Long Parameter List | Introduce Parameter Object, Preserve Whole Object |
| Data Clumps | Extract Class, Introduce Parameter Object |
| Switch Statements | Replace Conditional with Polymorphism, Replace Type Code with Strategy |
| Temporary Field | Extract Class, Introduce Null Object |
| Refused Bequest | Replace Inheritance with Delegation |
| Divergent Change | Extract Class |
| Shotgun Surgery | Move Method, Move Field, Inline Class |
| Duplicate Code | Extract Method, Pull Up Method, Form Template Method |
| Dead Code | Remove it (version control has history) |
| Lazy Class | Inline Class, Collapse Hierarchy |
| Speculative Generality | Collapse Hierarchy, Inline Class, Remove Parameter |
| Feature Envy | Move Method, Extract Method |
| Inappropriate Intimacy | Move Method, Extract Class, Hide Delegate |
| Message Chains | Hide Delegate, Extract Method |
| Middle Man | Remove Middle Man, Inline Method |

---

## §14.5: Refactoring Safety Checklist

Every refactoring operation MUST follow this protocol:

| # | Step | Detail |
|---|------|--------|
| 1 | **Test baseline** | Run full project test suite — all tests must pass BEFORE refactoring begins. Record baseline count. |
| 2 | **Identify scope** | Define exactly which classes/methods/modules are being refactored. Document blast radius. |
| 3 | **Choose technique** | Select technique from §14.3. Document the code smell being addressed (from §14.2). |
| 4 | **Apply incrementally** | One technique at a time. Run tests after each technique application. NEVER batch multiple techniques without intermediate test runs. |
| 5 | **Verify behavior** | Every test that passed before MUST still pass after. No behavioral changes — only structural improvements. |
| 6 | **Measure improvement** | Compare before/after: CC, file length, method length, coupling metrics. Document measurable gains. |
| 7 | **Review** | Refactored code passes all Code Reviewer dimensions (Clean Code, SOLID, Architecture, Complexity, Efficiency, Pre-Commit). |

---

## §14.6: Refactoring and Green by Design Alignment

Refactoring directly supports Green by Design goals:

| Green Mechanism | Refactoring Contribution |
|-----------------|-------------------------|
| **CC ≤10** | Decompose Conditional, Extract Method reduce complexity below threshold |
| **No O(n²+)** | Refactoring to efficient algorithms when smells reveal performance issues |
| **Caching patterns** | Extract Class for cache-aware services when Efficiency Review flags repeated reads |
| **Event-driven** | Extract Class + Move Method to isolate polling → replace with event consumers |
| **Batch limits** | Extract Class + Extract Method keep files under 300 lines, methods under 40 lines |
| **JIT loading** | Refactoring toward composition/delegation reduces unnecessary object graphs |

> **Key principle**: Green enforcement prevents waste in new code. Refactoring skills cure waste in existing code. Together, they ensure continuous code health across the project lifecycle.
