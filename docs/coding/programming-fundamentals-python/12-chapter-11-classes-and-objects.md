# Chapter 11: Classes and objects


As programs grow, data and the functions that work on it belong together. A **class** bundles them into a new type of your own, and each value of that type is an **object**. This chapter shows how to define classes, give them behaviour, protect their data, and relate them through composition and inheritance. This style of programming is called **object-oriented programming** (OOP).

## 11.1 Why classes?

You have used objects all along. A string is an object of class `str`, and `"hi".upper()` calls one of its **methods**, a function attached to the object. A list is an object that holds data (its items) and has methods (`append`, `sort`) that work on that data.

Without classes, a bank account might be a dictionary plus a few separate functions, and nothing stops any part of the program from setting the balance to `"banana"`. A class keeps the data and the rules for changing it in one place.

## 11.2 Defining a class

```python
class BankAccount:
    """A simple bank account that keeps a running balance."""

    def __init__(self, owner: str, balance: float = 0.0):
        self.owner = owner
        self.balance = balance

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise ValueError("deposit must be positive")
        self.balance += amount

    def withdraw(self, amount: float) -> None:
        if amount > self.balance:
            raise ValueError("insufficient funds")
        self.balance -= amount


ada = BankAccount("Ada", 100)
grace = BankAccount("Grace")
ada.deposit(50)
ada.withdraw(30)
grace.deposit(20)
print(ada.owner, ada.balance)
print(grace.owner, grace.balance)
print(type(ada))
```

Output:

```text
Ada 120
Grace 20.0
<class '__main__.BankAccount'>
```

Piece by piece:

- `class BankAccount:` creates a new type. Class names use `CapitalisedWords` by convention.
- `BankAccount("Ada", 100)` creates an object, an **instance** of the class. Python makes a new empty object and calls `__init__` to set it up.
- `__init__` is the **initialiser**. Its job is to give the new object its starting **attributes**, the data it carries: `self.owner` and `self.balance`.
- `self` is the object being worked on. Python passes it automatically: `ada.deposit(50)` becomes `BankAccount.deposit(ada, 50)`. Every method takes `self` as its first parameter.
- Each instance has its own attributes. Depositing into `ada` does not touch `grace`.

Printing the object itself gives something unhelpful, such as `<__main__.BankAccount object at 0x7f635e136e40>`, where the number is a memory address that changes every run. The next section fixes that.

## 11.3 Special methods

Methods whose names start and end with double underscores, nicknamed **dunder methods**, let your objects work with Python’s built-in operations. `__repr__` gives a developer-facing description, used by the REPL and inside lists. `__str__` gives the friendly version used by `print`. `__eq__` defines `==`, and `__add__` defines `+`.

```python
class Point:
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y

    def __repr__(self) -> str:
        return f"Point({self.x}, {self.y})"

    def __str__(self) -> str:
        return f"({self.x}, {self.y})"

    def __eq__(self, other) -> bool:
        if not isinstance(other, Point):
            return NotImplemented
        return self.x == other.x and self.y == other.y

    def __add__(self, other: "Point") -> "Point":
        return Point(self.x + other.x, self.y + other.y)

    def distance_to(self, other: "Point") -> float:
        return ((self.x - other.x) ** 2 + (self.y - other.y) ** 2) ** 0.5


p = Point(3, 4)
q = Point(1, 2)
print(p)
print(repr(p))
print([p, q])
print(p + q)
print(p == Point(3, 4), p == q)
print(p.distance_to(Point(0, 0)))
```

Output:

```text
(3, 4)
Point(3, 4)
[Point(3, 4), Point(1, 2)]
(4, 6)
True False
5.0
```

Without `__eq__`, `==` would compare identity, and two points with the same coordinates would be “not equal”. Returning `NotImplemented` tells Python “I don’t know how to compare with that type”, which is better than guessing. Always write a `__repr__`: it makes debugging far easier. The full list of special methods is in the [Data model](https://docs.python.org/3/reference/datamodel.html) chapter of the language reference.

## 11.4 Protecting data with properties

Python has no truly private attributes. By convention, a name starting with one underscore, such as `self._celsius`, means “internal: do not touch from outside”. A **property** lets you keep an attribute’s simple syntax while running code when it is read or set, which is the place to enforce rules.

```python
class Temperature:
    def __init__(self, celsius: float):
        self.celsius = celsius           # goes through the setter below

    @property
    def celsius(self) -> float:
        return self._celsius

    @celsius.setter
    def celsius(self, value: float) -> None:
        if value < -273.15:
            raise ValueError(f"{value} is below absolute zero")
        self._celsius = value

    @property
    def fahrenheit(self) -> float:       # computed, read-only
        return self._celsius * 9 / 5 + 32


t = Temperature(25)
print(t.celsius, t.fahrenheit)
t.celsius = 100
print(t.fahrenheit)
try:
    t.celsius = -300
except ValueError as error:
    print(error)
```

Output:

```text
25 77.0
212.0
-300 is below absolute zero
```

The `@property` line is a **decorator**: it wraps the method so that `t.fahrenheit` calls it without parentheses. The object can now never hold an impossible temperature, and `fahrenheit` is always consistent with `celsius` because it is computed, not stored. Keeping an object’s data valid at all times is called maintaining its **invariants**.

## 11.5 Dataclasses

Many classes exist mainly to hold data. Writing `__init__`, `__repr__` and `__eq__` for each is tedious, and the standard library’s `dataclasses` module writes them for you from a list of typed fields.

```python
from dataclasses import dataclass, field


@dataclass
class Item:
    name: str
    price: float
    quantity: int = 1

    def total(self) -> float:
        return self.price * self.quantity


@dataclass
class Order:
    customer: str
    items: list[Item] = field(default_factory=list)

    def add(self, item: Item) -> None:
        self.items.append(item)

    def total(self) -> float:
        return sum(item.total() for item in self.items)


order = Order("Ada")
order.add(Item("Notebook", 3.50, 2))
order.add(Item("Pen", 1.25))
print(order.items[0])
print(f"{order.customer} owes {order.total():.2f}")
print(Item("Pen", 1.25) == Item("Pen", 1.25))
```

Output:

```text
Item(name='Notebook', price=3.5, quantity=2)
Ada owes 8.25
True
```

`field(default_factory=list)` gives each order its own new list, avoiding the shared-default trap from the Common mistakes in Chapter 6. Reach for `@dataclass` whenever a class is mostly data; the [dataclasses documentation](https://docs.python.org/3/library/dataclasses.html) covers options such as `frozen=True` for immutable objects.

## 11.6 Composition

`Order` above contains `Item` objects. Building bigger objects out of smaller ones is **composition**, described as a “has-a” relationship: an order has items. Composition is the most common and most flexible way to structure object-oriented code. Each class stays small and focused, and you can change one without disturbing the others.

## 11.7 Inheritance and polymorphism

**Inheritance** creates a new class from an existing one, described as an “is-a” relationship: a square is a rectangle. The new **subclass** gets all the methods of its **superclass** and can add to them or replace them (**override** them). `super()` calls the superclass’s version of a method.

```python
import math


class Shape:
    def __init__(self, name: str):
        self.name = name

    def area(self) -> float:
        raise NotImplementedError("each shape must define area()")

    def describe(self) -> str:
        return f"{self.name} with area {self.area():.2f}"


class Rectangle(Shape):
    def __init__(self, width: float, height: float):
        super().__init__("rectangle")
        self.width = width
        self.height = height

    def area(self) -> float:
        return self.width * self.height


class Square(Rectangle):
    def __init__(self, side: float):
        super().__init__(side, side)
        self.name = "square"


class Circle(Shape):
    def __init__(self, radius: float):
        super().__init__("circle")
        self.radius = radius

    def area(self) -> float:
        return math.pi * self.radius ** 2


shapes = [Rectangle(3, 4), Square(2), Circle(1)]
for shape in shapes:
    print(shape.describe())

print(isinstance(Square(2), Rectangle), isinstance(Square(2), Circle))
```

Output:

```text
rectangle with area 12.00
square with area 4.00
circle with area 3.14
True False
```

The loop calls `describe` on each shape without knowing which kind it is, and each one computes its own area. This is **polymorphism**: one interface, many implementations. Python takes it further with **duck typing**: any object with an `area` method would work in that loop, whether or not it inherits from `Shape` (“if it walks like a duck and quacks like a duck”).

Inheritance is powerful but easy to overuse. Deep hierarchies become hard to follow, and a change to a superclass can break subclasses far away. A good rule: prefer composition, and use inheritance only for a genuine “is-a” relationship where the subclass can be used anywhere the superclass is expected. The *Clean Code and Software Design* book in this series covers these design principles in depth.

## 11.8 Class attributes

Attributes set on `self` belong to one instance. Attributes assigned directly in the class body belong to the class and are shared by all instances. Use them for constants and shared counters, and never for mutable data that each object should own.

```python
class Counter:
    count = 0              # class attribute, shared by every instance

    def __init__(self, name: str):
        self.name = name   # instance attribute, one per object
        Counter.count += 1


a = Counter("a")
b = Counter("b")
print(Counter.count, a.count, b.name)
```

Output:

```text
2 2 b
```

## 11.9 When to write a class

Write a class when you have data and operations that belong together and rules that must always hold, or when you will create many similar objects. Do not write a class just because you can: a few functions and a dictionary are often simpler. A class with only `__init__` and one other method is usually better as a function; a class that is only data is a dataclass.

## Common mistakes

- Forgetting `self` as the first parameter of a method, or forgetting `self.` when reading an attribute inside a method.
- Calling the class without parentheses: `account = BankAccount` refers to the class itself and creates nothing.
- Using a mutable class attribute for per-object data, so every object shares one list.
- Building deep inheritance trees where composition would do.
- Forgetting `__repr__`, and then debugging with unreadable `<object at 0x...>` output.

## Summary

- A class defines a new type; `__init__` sets up each new instance’s attributes.
- Methods receive the instance as `self`.
- Dunder methods (`__repr__`, `__str__`, `__eq__`, `__add__`) connect your objects to Python’s operations.
- Properties enforce rules while keeping attribute syntax; dataclasses remove boilerplate.
- Prefer composition (“has-a”); use inheritance (“is-a”) sparingly; rely on polymorphism.

## Exercises

11.1 Add a `__repr__` to `BankAccount` and a `transfer(self, other, amount)` method that moves money between two accounts, refusing if funds are insufficient.

11.2 Write a `Rectangle` dataclass with `width` and `height`, and methods `area`, `perimeter` and `is_square`.

11.3 Write a `Stack` class with `push`, `pop`, `peek`, `is_empty` and `__len__`, storing items in a list. `pop` on an empty stack should raise `IndexError` with a clear message.

11.4 Add a `Triangle(base, height)` class to the shapes example. Check that the existing loop works with it unchanged.

11.5 Write a `Library` class that holds `Book` dataclasses (title, author, available) with methods to add a book, lend a book by title, return it, and list available titles.
