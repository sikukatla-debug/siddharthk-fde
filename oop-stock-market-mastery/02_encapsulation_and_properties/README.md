# 02 · Encapsulation and properties

Treat an account like a cash counter. Everyone can check the balance, but deposits must go through a clerk who checks the amount. A property gives ordinary-looking attribute access a rule.

## Run it

From this lesson folder, with Python 3.11 or newer:

```sh
python lesson.py
```

Output from this example:

```text
Available: INR 10000.00
Rejected: Quantity must be a positive whole number
```

## Walk through the code

1. Create the account with a literal demo key. Double underscores name-mangle the attribute to reduce accidental access.
2. Deposit INR 10,000 through `deposit()`. `balance` exposes the result through a read-only property.
3. Set `order.quantity`. Both the constructor and later changes use the same setter.
4. Attempt a negative update. Validation raises before assignment, so the previous quantity survives.

## Class relationships

![Class diagram](assets/classes.svg)

<details><summary>View editable Mermaid diagram</summary>

```mermaid
classDiagram
    class Account {
        __init__()
        balance()
        deposit()
        matches_key()
    }
    class Order {
        __init__()
        quantity()
    }

```

</details>

## Data flow

![Data flow](assets/flow.svg)

<details><summary>View editable Mermaid flow</summary>

```mermaid
flowchart TD
    n0["Receive new quantity"]
    n1["Validate type and sign"]
    n2["Store valid quantity"]
    n0 --> n1 --> n2
```

</details>

## Common pitfalls

A leading underscore is a convention. Name mangling is not encryption or access control. A read-only property protects the public interface, not the process memory.

## Try it

1. What happens if you assign `account.balance = 500`?

   <details><summary>Solution</summary>

   Python raises `AttributeError` because `balance` has no setter. Use `deposit()` for an increase.

   </details>

2. Try setting quantity to `True`. Why reject it?

   <details><summary>Solution</summary>

   `bool` is a subclass of `int`. The setter uses `type(value) is int` to require a genuine whole-number quantity.

   </details>

[Back to syllabus](../README.md) · [Next lesson](../03_inheritance/README.md)
