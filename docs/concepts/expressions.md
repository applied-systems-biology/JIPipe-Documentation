## Expressions

<a id="Expressions"></a>

JIPipe features its own expression language that is used for generating or filtering statistics or data, dynamically adapting parameters, configuring project or application settings, and more. Thus, it is useful to be familiar with the expression language and associated features.

!!! note

    JIPipe expressions do not work only on numbers or text, but also on complex data types like lists, maps, or objects. The exact use case depends on the node/parameter.

Expression-style parameters can be easily identified by the term *Expression* :

![Identifying expressions](../assets/images/concepts_expressions_identification.png){ loading=lazy }

Some expressions also indicate when or how many times they are executed:

![Additional indication](../assets/images/concepts_expressions_usage.png){ loading=lazy } Each expression parameter comes with an **Edit** button that opens an editor that lists all available operations, variables, and constants. The editor also applies a syntax check. ![Expression editor](../assets/images/concepts_expressions_editor.png){ loading=lazy } The expression language has six basic components:

`Constants`

:   Predefined values that are useful for a variety of tasks, including e, pi, NaN, or infinity.

`Operators`

:   A variety of operators for processing numbers, text, or lists.

`Functions`

:   Functions to process the variables/constants

`Literals`

:   Quoted strings or numbers

`Variables`

:   Values that are usually received from outside (for example, from a node's workload).

    👉 JIPipe identifies anything that it does not know as variable, so typos with constants/operators/functions/literals may yield errors about missing variables.

### Empty expressions

Empty expressions automatically fall back to the boolean constant `true`, which is derived from the original purpose of expression to be used for data filtering.

### Testing expressions

JIPipe provides a developer tool that allows you to play around with expressions similar to a calculator. You can find it by navigating to **Tools → Development → Calculator** ![The calculator tool](../assets/images/concepts_expressions_calculator.png){ loading=lazy }

### Accessing variables

Variables are usually received from outside and may include annotations, data, measurements, or other values. Most expression-based parameters provide information to the expression editor which variables are available. ![Information about variables](../assets/images/concepts_expressions_variables.png){ loading=lazy }

!!! note

    There are certain variables that cannot be known by the JIPipe user interface, for example, if they are generated during the runtime. In such cases, the editor will indicate those via placeholders `...`. In certain cases, the editor will try to estimate the variables from cached values.

To access a variable within an expression, type it in:

```JavaScript
"hello" + myVariable
```

If the variable name contains special reserved characters or spaces, you will have to use the resolve operator `$` or `GET_VARIABLE`:

```JavaScript
"hello" + $"My Variable"
"hello" + GET_VARIABLE("My Variable")
"hello" + GET_VARIABLE("My Variable", "default value") // Returns "default value" if the variable does not exist
```

!!! tip

    If you have trouble with remembering the syntax, use the **Insert variable** button above the expression field inside the editor. Type in the name and the editor will insert the correct variable query at the cursor.

### Data conversion

Especially when working with [text annotations](annotations.md), it is common to convert data into another format. The expression language includes a variety of conversion operations:

`To number`

:   Use `TO_NUMBER` or it's short form `NUM` to convert inputs into numbers.

    ```JavaScript
    NUM("5") // Result is 5.0
    NUM(true) // Result is 1.0
    NUM(false) // Result is 0.0
    ```

    If you want an integer number, you can also use `TO_INTEGER`

    ```JavaScript
    TO_INTEGER("5") // Result is 5
    TO_INTEGER(true) // Result is 1
    TO_INTEGER(false) // Result is 0
    TO_INTEGER(5.2) // Result is 5
    ```

`To boolean`

:   Use `TO_BOOLEAN` to convert data into true/false.

    - For numbers, all values = 1 are converted to `true`, otherwise `false`
    - For strings, all values that have a case-insensitve match to `"TRUE"`, `"T"`, `"ON"`, `"YES"`, or `"Y"` are converted to `true`

### Multiple statements

The JIPipe expression language supports multiple statements that are concatenated with the `;` operator. The result of the expression is always the *last* statement. This is for example useful if you require to set variables within the expression or want to temporarily overwrite the result without deleting the formula.

!!! tip

    New lines will be ignored by the parser, so you can have multi-line expressions

#### Example: setting variables

```JAVASCRIPT
SET_VARIABLE("a", e^(SQRT(5)));
a^2 + a^3
```

Will return the result of `a^2 + a^3`.

!!! warning

    Please be careful when setting variables. You might overwrite a variable that is not reset on the next iteration

#### Example: temporarily deactivate filter

```JAVASCRIPT
name CONTAINS "experiment1"; true
```

Will always return `true`

### Quantities

The expression language contains methods to work with quantities (values with units) and allows you to do conversions and extracting information.

#### Example: Extracting the unit

```JavaScript
QUANTITY_GET_UNIT("1 microns")
```

Will return `"microns"`

#### Example: Extracting the value

```JavaScript
QUANTITY_GET_VALUE("1 microns")
```

Will return `1`

#### Example: Unit conversion

```JavaScript
QUANTITY_CONVERT("1 microns", "mm")
```

Will return `"0.001 mm"`

#### Supported units

px, pixels, pixel, nm, µm, microns, micron, mm, cm, dm, m, km, inch, in, foot, ft, yard, yd, ng, µg, mg, g, kg, t, Da, oz, lb, ns, µs, ms, s, min, h, d

### Lists/arrays

Expressions come with a variety of operators to work with arrays/lists.

#### Creating and combining arrays

Arrays are created via the `ARRAY` function

```JavaScript
ARRAY(1, 2, 3)
ARRAY("a", 5, 6)
```

Arrays can also be added together:

```JavaScript
ARRAY(1, 5, 8) + ARRAY(1, 2, 3)
```

, which would result in the output `[1.0,5.0,8.0,1.0,2.0,3.0]`.

#### Extracting values

To extract an element from an array, use the `@`/`[]` operator or `GET_ITEM`/`GET_ITEM_OR_DEFAULT`:

```JavaScript
ARRAY(1, 2, 3) @ 0
ARRAY(1, 2, 3)[0]
GET_ITEM(ARRAY(1, 2, 3), 0)
```

all return 1.

!!! note

    The bracket operator `[]` is slightly experimental and might not work fully in all cases.

#### Checking for item existence

The `IN`/`CONTAINS` operators can be used to check if an item is contained within an array.

```JavaScript
5 IN ARRAY(1, 5, 8)
ARRAY(1, 5, 8) CONTAINS 5
```

#### Example: applying a function per array element

```JavaScript
TRANSFORM_ARRAY(ARRAY(1, 5, 8), ${ SQRT(value) })
```

Results in `[1.0,2.23606797749979,2.8284271247461903]`. The ${ ... } operator is syntactic sugar to avoid having to manually escape more complex functions and can in this case be replaced with `"SQRT(value)"`

### Maps

Expressions can handle map-like structures and come with functions to create maps and extract information.

#### Creating maps

Maps can be created using the `MAP()` function that receives a list of arrays with two items (key and value). For better readability, we recommend to use the `PAIR(key, value)` function or the `key: value` operator.

```JavaScript
MAP(ARRAY("a", 1), ARRAY("b", 2))
MAP(PAIR("a", 1), PAIR("b", 2))
MAP("a": 1, "b": 2)
```

All return a map `{"a":1.0,"b":2.0}`

#### Checking for key existence

Similar to Python, the IN operator checks the key set of the map:

```JavaScript
"a" IN MAP("a": 1, "b": 2)
```

#### Extracting values

To extract a value from a map, use the `@`/`[]` operator or `GET_ITEM`/`GET_ITEM_OR_DEFAULT`:

```JavaScript
MAP("a": 1, "b": 2) @ "a"
MAP("a": 1, "b": 2)["a"]
GET_ITEM(MAP("a": 1, "b": 2), "a")
```

### JSON

Data can be converted from and to JSON.

#### Parsing JSON

Use the `PARSE_JSON` method to convert JSON data into a map/boolean/array/number:

```JavaScript
PARSE_JSON("{\"a\":1.0,\"b\":2.0}")
```

#### Creating JSON

Use the `TO_JSON` method to convert an object into JSON:

```JavaScript
TO_JSON(MAP("a": 1, "b": 2))
```

### Conditional value (if/else/switch)

The expression language supports the simple conditional processing.

#### If-else

Use the `IF_ELSE` function to return the second or the third parameter depending on the first parameter.

```JavaScript
IF_ELSE(1  3, "Universe works as expected", "The matrix is broken")
```

will return "Universe works as expected".

!!! note

    Please note that due to limitations in the parser, IF_ELSE does not apply lazy parsing, i.e. all three parameters are always evaluated and cannot contain missing variables etc.

    An example would be

    ```JavaScript
                    SET_VARIABLE("a", 5);
    IF_ELSE_EXPR(1  3, a * 2, b * 2)
    ```

    that will crash due to a missing variable "b".

#### If-else (lazy)

If you know that one of the `IF_ELSE` branches will yield an error, you can use `IF_ELSE_EXPR` that would receive the branching code as strings.

```JavaScript
                SET_VARIABLE("a", 5);
IF_ELSE_EXPR(1  3, "a * 2", "b * 2")
```

will return "10" without throwing an error.

#### Switch-case

A common feature of many programming languages is a function that maps values to other values. This is accessible via the `SWITCH_MAP` function.

```JavaScript
SET_VARIABLE("a", 5);
SWITCH_MAP(a, CASE(1, "one"), CASE(5, "five"), CASE(7, "seven"))
```

returns 5.

If the matched value is not present, it stays unchanged.

```JavaScript
SET_VARIABLE("a", 15);
SWITCH_MAP(a, CASE(1, "one"), CASE(5, "five"), CASE(7, "seven"))
```

returns 15.

!!! tip

    You can also use the pair operator `key: value` or any `ARRAY` instead of `CASE`:

    ```JavaScript
                    SET_VARIABLE("a", 5);
    SWITCH_MAP(a, 1: "one", 5: "five", 7: "seven")
    ```

#### Switch-case (ladder)

Chaining multiple `IF_ELSE` methods can become unreadable. This is why JIPipe provides the `SWITCH` and `CASE(condition, value)` functions. The surrounding `SWITCH` would select the first `CASE` where the condition is `true` and return its value.

!!! tip

    Use line breaks to increase the readability.

```JavaScript
                SET_VARIABLE("a", 5);
SWITCH(CASE(a == 1, "one"),
       CASE(a == 5, "five"),
       CASE(a == 7, "seven"))
```

returns "five".

!!! note

    If no case matches, the function will return `null`, which may cause errors. To avoid this, create a default case:

    ```JavaScript
                        SET_VARIABLE("a", 100);
    SWITCH(CASE(a == 1, "one"),
           CASE(a == 5, "five"),
           CASE(a == 7, "seven"),
           CASE(true, "Unknown"))
    ```

    returns "Unknown"

!!! tip

    If you want to do lazy-evaluation, return strings and wrap the result of `SWITCH` into `EVALUATE`.

    ```JavaScript
                        SET_VARIABLE("a", 5);
    SET_VARIABLE("b", 2.5);
    EVALUATE(SWITCH(CASE(a == 1, ${ c * 2 } ),
           CASE(a == 5, ${ b * 2 } ),
           CASE(a == 7, ${ c * 2.5 } ),
           CASE(true, "nan")))
    ```

    returns 5.0. The ${ ... } operator is syntactic sugar to avoid having to manually escape more complex functions. `${ c * 2 }` is equivalent to `"${ c * 2 }"`

#### Switch-case (ladder, legacy)

There is an alternative variant to `SWITCH` and `CASE` called `SWITCH_CASE`. Instead of having two functions, there is only one `SWITCH_CASE` function where the odd-indexed parameters are mapped to the condition and even-indexed parameters to the values.

```JavaScript
                SET_VARIABLE("a", 5);
SWITCH_CASE(a == 1, "one", a == 5, "five", a == 7, "seven", true, "Unknown")
```

### Reference: Constants

The expression language defines the following constants:

| Name | Value | Description |
| --- | --- | --- |
| `false` | false | A boolean false value |
| `true` | false | A boolean true value |
| `e` | 2.718281828459045 | Euler's number |
| `new_line` | "\n" | A new line string (for text) |
| `null` | null | Java's null pointer |
| `nan` | NaN | Floating point (double) NaN |
| `ninf` | -∞ | Floating point (double) negative infinity |
| `inf` | ∞ | Floating point (double) positive infinity |
| `pi` | 3.141592653589793 | PI |
| `tau` | 6.283185307179586 | 2x PI |

### Reference: Operators

The following operators are supported, ordered by their precedence (i.e. operators that are higher up are executed before the others)

| Precedence | Operator | Supported types | Description | Example |
| --- | --- | --- | --- | --- |
| 12 | `-x` | Numbers | Negate number | `-10` |
| 10 | `$x` | Strings | Resolves a variable | `$"my variable"` |
| 10 | `x^y` | Numbers | Divides two numbers | `5 / 10` |
| 9 | `x @ y`
 `x AT y` | Lists/Maps/Strings (left), Numbers/Strings (right) | Accesses an element from a list (by index), gets an element from a map, or gets the character at a specific position | `ARRAY(1, 2, 3) @ 0` |
| 7 | `x EXISTS` | Strings | Returns true if a variable with the given value exists, otherwise false | `"my variable" EXISTS` |
| 7 | `x * y` | Numbers | Multiplies two numbers | `5 * 10` |
| 7 | `x / y` | Numbers | Divides two numbers | `5 / 10` |
| 7 | `x % y` | Numbers | Applies modulo division | `11 % 3` |
| 6 | `x - y` | Numbers | Subtract two numbers | `11 - 3` |
| 6 | x CONTAINS y y IN x | Lists/Strings | Check if a lists/string contains an element/substring | `1 IN ARRAY(1, 2, 3)` |
| 6 | `x + y` | Numbers/Strings/Lists | Adds two numbers/lists/strings | 11 + 3 ARRAY(1,2) + ARRAY(3) "a" + "b" |
| 5 | `x y` | Numbers | Less than | `5 10` |
| 5 | `x y` | Numbers | Greater than | `5 10` |
| 5 | `x = y` | Numbers | Less than or equal | `5 = 10` |
| 5 | `x = y` | Numbers | Greater than or equal | `5 = 10` |
| 5 | x == y x EQUALS y | Anything | Equality check | `1 == 1` |
| 5 | x != y x UNEQUAL y | Anything | Inequality check | `value != 10` |
| 3 | !x NOT x | Boolean | Invert boolean | `NOT value IN ARRAY(1, 2, 3)` |
| 2 | x y x AND y | Boolean | Boolean AND | `Area 5 AND Area 10` |
| 2 | x \| y x OR y | Boolean | Boolean OR | `Area 5 OR Area 10` |
