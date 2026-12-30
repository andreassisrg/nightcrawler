# Design patterns

Patterns name solutions to recurring forces. Start from the force, never from the
pattern. The cost is indirection: a reader has to follow one more hop.

## Choosing

1. State what varies today, with at least two real cases, or the boundary that must be
   replaceable. "It may change someday" is not a force.
2. Try the plain form: a function, a parameter, a map, a small interface.
3. Use the pattern only if the plain form makes a named change harder. Follow the
   project's existing form of it.
4. Prefer composing small parts to inheriting behavior.
5. Use the pattern's name only when readers will gain from it, and write in the decision
   which simpler option was rejected.

| Force | Try first | Pattern | Signs of misuse |
|---|---|---|---|
| Interchangeable rules or algorithms | Function argument or map | Strategy | One implementation; the choice never varies |
| Behavior depends on lifecycle state | Transition table | State | States with no different behavior |
| Foreign interface does not match ours | Conversion function | Adapter | Provider types still leak through |
| A subsystem is awkward to use | One module function | Facade | It only forwards every call |
| Add behavior around the same interface | Explicit call at one place | Decorator, middleware | Order matters but is hidden |
| Control access, laziness or caching | Explicit check or cache | Proxy | Callers cannot tell a remote call can fail |
| Creation varies or needs validation | Constructor function | Factory Method, Abstract Factory | A factory for one type |
| Many optional parts, valid as a whole | Options object | Builder | Allows an incomplete result |
| Shared steps, few differing points | Function with callbacks | Template Method | Subclasses must know the parent's order |
| Several parties react to a change | Direct calls | Observer, domain event | Needed order or failure is lost |
| Request must be queued, retried or undone | Plain data record | Command | A class per call, never stored |
| Steps may handle or pass on a request | List of functions | Chain of Responsibility | Nobody handles it and nothing says so |
| Tree treated like its leaf | Recursive data type | Composite | Operations meaningless for leaves |
| Domain code tied to storage | Query functions behind an interface | Repository | Generic methods that expose the ORM |
| Several writes succeed or fail together | Database transaction | Unit of Work | Reimplements what the database gives |

Singleton is rarely right: create one instance at startup and pass it in. Shared global
access hides dependencies and leaks state between tests.

## Checks

- Could a reader follow the main path without opening every class?
- Would deleting the abstraction leave the code shorter and just as safe?
- Do two patterns solve the same force side by side?
- Does the project already have a mechanism for this?
