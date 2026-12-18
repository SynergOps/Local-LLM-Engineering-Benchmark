# Solution: T1 — Scheduling Logic Puzzle

## Reasoning

### Step 1: Analyze Constraint 3
- Compilers talk is in an odd-numbered slot (1 or 3)
- Dana gives the Compilers talk
- → Dana must speak in slot 1 or 3

### Step 2: Analyze Constraint 1
- Networking is immediately before Amina
- → Amina cannot be in slot 1 (no slot 0)
- → Amina must be in slot 2, 3, or 4

### Step 3: Combine Constraints 1 and 3
- If Dana is in slot 1: Amina can be in 2 (Network→Amina), or 3, or 4
- If Dana is in slot 3: Amina could be in slot 4, but then Carlos must be later...
- So Dana must be in slot 1
- → Slot 1: Dana - Compilers
- → Slot 2: ? - Networking (immediately before Amina)
- → Amina must be in slot 3 (since Networking is before her)
- → Slot 3: Amina - ?

### Step 4: Analyze Constraint 4
- Carlos speaks in later slot than Amina
- Amina is in slot 3, so Carlos must be in slot 4
- Carlos cannot talk about Databases
- → Slot 4: Carlos - ? (not Databases, so must be Security)
- → Slot 3: Amina - Databases (only topic left)

### Step 5: Analyze Constraint 2
- Ben not in slot 1 (Dana is there)
- Ben not in slot 4 (Carlos is there)
- Ben not doing Databases (Amina is doing that)
- → Ben must be in slot 2, talking about Networking
- ✓ This matches: Networking is immediately before Amina

---

## Final Schedule

| Slot | Speaker  | Topic        |
|------|----------|--------------|
| 1    | Dana     | Compilers    |
| 2    | Ben      | Networking   |
| 3    | Amina    | Databases    |
| 4    | Carlos   | Security     |

---

## Verification

| Constraint | Requirement | Satisfied |
|------------|-------------|-----------|
| 1 | Networking (slot 2) immediately before Amina (slot 3) | ✓ Yes |
| 2 | Ben in slot 2 (not first/last), not Databases (Networking) | ✓ Yes |
| 3 | Compilers in slot 1 (odd), Dana gives it | ✓ Yes |
| 4 | Carlos in slot 4 (later than Amina's slot 3), not Databases (Security) | ✓ Yes |

**All constraints satisfied!**
