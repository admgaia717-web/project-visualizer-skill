# Mermaid Diagram Patterns Reference

## Graph Types

### Flowchart (structure, architecture)
```mermaid
graph TD
    A[Start] --> B{Decision}
    B -->|Yes| C[Action]
    B -->|No| D[Other]
```

### Sequence Diagram (API flows, interactions)
```mermaid
sequenceDiagram
    Client->>Server: Request
    Server->>DB: Query
    DB-->>Server: Result
    Server-->>Client: Response
```

### Class Diagram (OOP structure)
```mermaid
classDiagram
    class Animal {
        +String name
        +move()
    }
    Animal <|-- Dog
```

### State Diagram (lifecycle, status)
```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Running: start
    Running --> Done: finish
```

### Pie Chart (distribution)
```mermaid
pie title Distribution
    "Code" : 60
    "Docs" : 20
    "Config" : 20
```

### Gantt (timeline, progress)
```mermaid
gantt
    title Project Timeline
    section Phase 1
    Task A :done, a1, 2024-01-01, 30d
    Task B :active, b1, after a1, 20d
```

## Node Shapes
- `[text]` — rectangle
- `(text)` — rounded
- `{text}` — diamond (decision)
- `[(text)]` — cylinder (database)
- `((text))` — circle
- `>text]` — flag

## Edge Types
- `-->` — solid arrow
- `-.->` — dotted arrow
- `==>` — thick arrow
- `---` — solid line (no arrow)
- `--text-->` — labeled arrow

## Subgraphs
```mermaid
graph TD
    subgraph Backend
        API --> DB
    end
    subgraph Frontend
        UI --> API
    end
```

## Tips
- Keep node IDs alphanumeric (no special chars)
- Use subgraphs to group related components
- Limit depth to 3-4 levels for readability
- Use direction: TD (top-down) for hierarchies, LR (left-right) for flows
