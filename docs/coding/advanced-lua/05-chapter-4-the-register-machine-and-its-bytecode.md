# Chapter 4: The Register Machine and Its Bytecode


Lua compiles your source to bytecode for a virtual machine, then runs that bytecode in one large C loop. The Handbook showed how to print a listing with `luac -l`. This chapter teaches you to read one fluently: the instruction format, the families of instructions, what the compiler optimises and what it leaves alone. With that skill you can answer performance questions by looking rather than guessing.

All listings in this chapter come from `luac` 5.4.6, with memory addresses masked. Lua 5.5 compiles the same source to almost identical code; Section 4.10 lists the differences.

## 4.1 A register machine

Most bytecode VMs (the JVM, CPython, WebAssembly) are **stack machines**: instructions push operands onto an evaluation stack and pop results off it, so `a = b + c` becomes push b, push c, add, store a. Since 5.0, Lua has been a **register machine**: each function owns a window of slots on the Lua stack, called registers, and instructions name their operands directly, so `a = b + c` is a single `ADD a b c` when all three are locals.

Register machines execute fewer instructions for the same work, at the price of larger instructions. Every Lua instruction is one 32-bit word with a 7-bit opcode and up to three operands:

| Format | Bits 31 to 24 | Bits 23 to 16 | Bit 15 | Bits 14 to 7 | Bits 6 to 0 |
| --- | --- | --- | --- | --- | --- |
| iABC | C (8) | B (8) | k (1) | A (8) | opcode (7) |
| iABx | Bx (17, unsigned) | | | A (8) | opcode (7) |
| iAsBx | sBx (17, signed) | | | A (8) | opcode (7) |
| iAx | Ax (25) | | | | opcode (7) |
| isJ | sJ (25, signed jump) | | | | opcode (7) |

`A` (8 bits) is almost always the destination register, so a function can use at most 255 registers, and the compiler caps local variables at 200 per function to leave room for temporaries. `B` and `C` (8 bits each) are source registers, small constants or immediate integers. The `k` bit says whether `C` names a register or a constant. `Bx` and `sBx` hold larger constant indices and jump offsets.

## 4.2 Reading a listing

Here is a small chunk and its complete listing:

```lua
local x = 1
y = 2
local function f(a, b)
  local c = a + b * 2
  return c, x, y
end
return f
```

```text
$ luac -l -l -p locals.lua

main <locals.lua:0,0> (6 instructions at 0x...)
0+ params, 2 slots, 1 upvalue, 2 locals, 2 constants, 1 function
	1	[1]	VARARGPREP	0
	2	[1]	LOADI    	0 1
	3	[2]	SETTABUP 	0 0 1k	; _ENV "y" 2
	4	[6]	CLOSURE  	1 0	; 0x...
	5	[7]	RETURN   	1 2 1k	; 1 out
	6	[7]	RETURN   	2 1 1k	; 0 out
constants (2) for 0x...:
	0	S	"y"
	1	I	2
locals (2) for 0x...:
	0	x	3	7
	1	f	5	7
upvalues (1) for 0x...:
	0	_ENV	1	0

function <locals.lua:3,6> (9 instructions at 0x...)
2 params, 6 slots, 2 upvalues, 3 locals, 2 constants, 0 functions
	1	[4]	MULK     	2 1 0	; 2
	2	[4]	MMBINK   	1 0 8 0	; __mul 2
	3	[4]	ADD      	2 0 2
	4	[4]	MMBIN    	0 2 6	; __add
	5	[5]	MOVE     	3 2
	6	[5]	GETUPVAL 	4 0	; x
	7	[5]	GETTABUP 	5 1 1	; _ENV "y"
	8	[5]	RETURN   	3 4 0	; 3 out
	9	[6]	RETURN0  	
constants (2) for 0x...:
	0	I	2
	1	S	"y"
locals (3) for 0x...:
	0	a	1	10
	1	b	1	10
	2	c	5	10
upvalues (2) for 0x...:
	0	x	1	0
	1	_ENV	0	0
```

Read it top to bottom.

**The header.** `main <locals.lua:0,0>` is the chunk itself. `0+ params` means zero fixed parameters plus varargs (every chunk is vararg). `2 slots` is its register count. `1 upvalue` is `_ENV`.

**The main chunk.** `VARARGPREP` sets up the vararg area. `LOADI 0 1` puts the integer 1 in register 0, which *is* the local `x`; declaring a local cost nothing beyond computing its value. `SETTABUP 0 0 1k` is the global assignment `y = 2`: upvalue 0 (`_ENV`), key constant 0 (`"y"`), value constant 1 (the integer 2, marked `k`). `CLOSURE 1 0` builds the closure for `f` into register 1, which is the local `f`.

**The function.** `2 params, 6 slots`: `a` and `b` are registers 0 and 1, `c` will be register 2, and registers 3 to 5 are temporaries.

- `MULK 2 1 0` computes `b * 2` into register 2 using constant 0 (the integer 2) directly.
- `MMBINK 1 0 8 0` is the **metamethod fallback** for the instruction before it. The arithmetic instructions handle numbers inline and, if they succeed, skip the next instruction. Only if an operand is not a number does execution fall into `MMBINK`, which calls `__mul`. Every arithmetic and bitwise instruction comes paired with one of these.
- `ADD 2 0 2` adds `a` and the temporary, leaving the result in register 2, which is now `c`.
- `MOVE 3 2`, `GETUPVAL 4 0`, `GETTABUP 5 1 1` place `c`, the upvalue `x` and the global `y` in three consecutive registers, and `RETURN 3 4 0` returns them: `B` = 4 means three values (B − 1).

The tables after each function list its constants (with type letters: `S` string, `I` integer, `F` float, `N` nil, `B` boolean), its locals with the instruction ranges where each is live, and its upvalues with where each one comes from: `1 0` means "register 0 of the enclosing function" (`x` is still on the enclosing stack), and `0 0` means "upvalue 0 of the enclosing function" (`_ENV`, passed down).

## 4.3 Specialised instructions

The 5.4 instruction set (and 5.5's) has many variants of the basic operations, each specialised for a common operand shape. Seeing which variant the compiler picked tells you how fast a line is.

```lua
local function update(e, dt)
  e.age = e.age + 1
  e.pos[1] = e.pos[1] + e.vel[1] * dt
  if e.hp <= 0 then e:die() end
end
return update
```

```text
$ luac -l -p special.lua

main <special.lua:0,0> (4 instructions at 0x...)
0+ params, 2 slots, 1 upvalue, 1 local, 0 constants, 1 function
	1	[1]	VARARGPREP	0
	2	[5]	CLOSURE  	0 0	; 0x...
	3	[6]	RETURN   	0 2 1	; 1 out
	4	[6]	RETURN   	1 1 1	; 0 out

function <special.lua:1,5> (20 instructions at 0x...)
2 params, 5 slots, 0 upvalues, 2 locals, 5 constants, 0 functions
	1	[2]	GETFIELD 	2 0 0	; "age"
	2	[2]	ADDI     	2 2 1
	3	[2]	MMBINI   	2 1 6 0	; __add
	4	[2]	SETFIELD 	0 0 2	; "age"
	5	[3]	GETFIELD 	2 0 1	; "pos"
	6	[3]	GETFIELD 	3 0 1	; "pos"
	7	[3]	GETI     	3 3 1
	8	[3]	GETFIELD 	4 0 2	; "vel"
	9	[3]	GETI     	4 4 1
	10	[3]	MUL      	4 4 1
	11	[3]	MMBIN    	4 1 8	; __mul
	12	[3]	ADD      	3 3 4
	13	[3]	MMBIN    	3 4 6	; __add
	14	[3]	SETI     	2 1 3
	15	[4]	GETFIELD 	2 0 3	; "hp"
	16	[4]	LEI      	2 0 0
	17	[4]	JMP      	2	; to 20
	18	[4]	SELF     	2 0 4k	; "die"
	19	[4]	CALL     	2 2 1	; 1 in 0 out
	20	[5]	RETURN0  	
```

| Instruction | Meaning | Chosen when |
| --- | --- | --- |
| `GETFIELD A B C` | `R[A] = R[B][K[C]]` with a short-string constant key | `e.age`, `e.pos` |
| `GETI A B C` | `R[A] = R[B][C]` with a small integer key | `pos[1]` |
| `GETTABLE A B C` | `R[A] = R[B][R[C]]` | the key is in a register |
| `ADDI A B sC` | `R[A] = R[B] + sC` with an immediate integer | `e.age + 1` |
| `ADDK`, `MULK`, ... | arithmetic with a constant operand | `b * 2.5`, `x + 1000000` |
| `EQI`, `LTI`, `LEI`, `GTI`, `GEI` | compare with an immediate integer | `e.hp <= 0` |
| `EQK` | compare with a constant | `s == "idle"` |
| `SELF A B C` | `R[A+1] = R[B]; R[A] = R[B][K[C]]` | method call `e:die()` |

Two things in the listing deserve a second look. First, `e.pos` is fetched twice (instructions 5 and 6): once as the table to assign into and once to read `pos[1]`. **The compiler does not eliminate common subexpressions.** If `e.pos` were an `__index` lookup, you would pay for it twice. Hoisting it into a local is a real optimisation:

```lua
local pos = e.pos
pos[1] = pos[1] + e.vel[1] * dt
```

Second, `if e.hp <= 0 then` compiled to `LEI` followed by `JMP`. Comparison instructions have no result register: they test, and if the outcome differs from `k` they skip the next instruction, which is a jump. Every conditional in Lua is this pair.

## 4.4 Branches, `and` and `or`

```lua
local function pick(a, b)
  local v = a and b or 10
  if a == 3 then return v end
  return not b
end
return pick
```

```text
$ luac -l -p branches.lua

main <branches.lua:0,0> (4 instructions at 0x...)
0+ params, 2 slots, 1 upvalue, 1 local, 0 constants, 1 function
	1	[1]	VARARGPREP	0
	2	[5]	CLOSURE  	0 0	; 0x...
	3	[6]	RETURN   	0 2 1	; 1 out
	4	[6]	RETURN   	1 1 1	; 0 out

function <branches.lua:1,5> (11 instructions at 0x...)
2 params, 4 slots, 0 upvalues, 3 locals, 0 constants, 0 functions
	1	[2]	TEST     	0 0
	2	[2]	JMP      	2	; to 5
	3	[2]	TESTSET  	2 1 1
	4	[2]	JMP      	1	; to 6
	5	[2]	LOADI    	2 10
	6	[3]	EQI      	0 3 0
	7	[3]	JMP      	1	; to 9
	8	[3]	RETURN1  	2
	9	[4]	NOT      	3 1
	10	[4]	RETURN1  	3
	11	[5]	RETURN0  	
```

`a and b or 10` became `TEST`, `TESTSET` and two jumps. `TEST A k` skips the next instruction if the truthiness of `R[A]` differs from `k`. `TESTSET A B k` does the same test on `R[B]` and, if the test does not skip, also copies `R[B]` into `R[A]`, which is exactly the short-circuit semantics of `and` and `or`: the result is one of the operands, not a boolean. `a == 3` became `EQI` with the immediate 3. `not b` is `NOT`, the only logical operator that produces a real boolean.

The pattern to remember: logical operators cost a test and a jump each, never a function call, and a value used only for control flow never materialises as a boolean.

## 4.5 Loops

```lua
local function sums(t)
  local s = 0
  for i = 1, #t do s = s + t[i] end
  for k, v in pairs(t) do s = s + v end
  return s
end
return sums
```

```text
$ luac -l -p loops.lua

main <loops.lua:0,0> (4 instructions at 0x...)
0+ params, 2 slots, 1 upvalue, 1 local, 0 constants, 1 function
	1	[1]	VARARGPREP	0
	2	[6]	CLOSURE  	0 0	; 0x...
	3	[7]	RETURN   	0 2 1	; 1 out
	4	[7]	RETURN   	1 1 1	; 0 out

function <loops.lua:1,6> (20 instructions at 0x...)
1 param, 9 slots, 1 upvalue, 12 locals, 1 constant, 0 functions
	1	[2]	LOADI    	1 0
	2	[3]	LOADI    	2 1
	3	[3]	LEN      	3 0
	4	[3]	LOADI    	4 1
	5	[3]	FORPREP  	2 3	; exit to 10
	6	[3]	GETTABLE 	6 0 5
	7	[3]	ADD      	1 1 6
	8	[3]	MMBIN    	1 6 6	; __add
	9	[3]	FORLOOP  	2 4	; to 6
	10	[4]	GETTABUP 	2 0 0	; _ENV "pairs"
	11	[4]	MOVE     	3 0
	12	[4]	CALL     	2 2 5	; 1 in 4 out
	13	[4]	TFORPREP 	2 2	; to 16
	14	[4]	ADD      	1 1 7
	15	[4]	MMBIN    	1 7 6	; __add
	16	[4]	TFORCALL 	2 2
	17	[4]	TFORLOOP 	2 4	; to 14
	18	[4]	CLOSE    	2
	19	[5]	RETURN   	1 2 0k	; 1 out
	20	[6]	RETURN   	2 1 0k	; 0 out
```

**Numeric `for`** uses three hidden registers (2, 3, 4 here) plus the visible control variable (register 5). `FORPREP` checks the start, limit and step once and, for an all-integer loop, precomputes the **iteration count**, so `FORLOOP` at the bottom only decrements a counter, adds the step and jumps back. The loop's per-iteration overhead is one instruction. The limit `#t` is evaluated once, before the loop, which is why `for i = 1, #t` is safe even if the body appends to `t`.

**Generic `for`** calls `pairs(t)` once to get the iterator function, state and initial control value (registers 2, 3, 4) plus a to-be-closed slot (register 5). `TFORPREP` jumps to `TFORCALL`, which calls the iterator; `TFORLOOP` stops when the first result is nil and otherwise jumps back to the body. Each iteration costs a function call, which is the gap Chapter 2 measured between a numeric loop and `pairs`. The `CLOSE 2` after the loop closes the to-be-closed slot, a 5.4 feature that lets an iterator release resources when the loop ends early.

## 4.6 What the compiler folds, and what it does not

Lua's compiler is a single pass from source to bytecode, with no separate optimiser. It does a few things well and leaves the rest to you.

```lua
local SIZE <const> = 16
local function f(x)
  local area = SIZE * SIZE        -- folded to 256
  local mix = 2 ^ 10 + 1          -- folded to 1025.0
  local s = "a" .. "b"            -- NOT folded
  if false then print("never") end
  return x * area + mix, s
end
return f
```

```text
$ luac -l -p folding.lua

main <folding.lua:0,0> (4 instructions at 0x...)
0+ params, 2 slots, 1 upvalue, 1 local, 0 constants, 1 function
	1	[1]	VARARGPREP	0
	2	[8]	CLOSURE  	0 0	; 0x...
	3	[9]	RETURN   	0 2 1	; 1 out
	4	[9]	RETURN   	1 1 1	; 0 out

function <folding.lua:2,8> (18 instructions at 0x...)
1 param, 6 slots, 1 upvalue, 4 locals, 4 constants, 0 functions
	1	[3]	LOADI    	1 256
	2	[4]	LOADF    	2 1025
	3	[5]	LOADK    	3 0	; "a"
	4	[5]	LOADK    	4 1	; "b"
	5	[5]	CONCAT   	3 2
	6	[6]	LOADFALSE	4
	7	[6]	TEST     	4 0
	8	[6]	JMP      	3	; to 12
	9	[6]	GETTABUP 	4 0 2	; _ENV "print"
	10	[6]	LOADK    	5 3	; "never"
	11	[6]	CALL     	4 2 1	; 1 in 0 out
	12	[7]	MUL      	4 0 1
	13	[7]	MMBIN    	0 1 8	; __mul
	14	[7]	ADD      	4 4 2
	15	[7]	MMBIN    	4 2 6	; __add
	16	[7]	MOVE     	5 3
	17	[7]	RETURN   	4 3 0	; 2 out
	18	[8]	RETURN0  	
```

**Folded:** numeric operations on constants, including constants declared with `<const>`. `SIZE * SIZE` became `LOADI 1 256` and `2 ^ 10 + 1` became `LOADF 2 1025`. A `<const>` local with a constant value occupies no register at all; every use is replaced by the value. This makes `<const>` the way to name magic numbers at zero cost.

**Not folded:** string concatenation of literals (`"a" .. "b"` still runs `CONCAT`), and dead code. `if false then ... end` still compiles to a test and a jump around the body. There is also no inlining, no loop-invariant hoisting and no common-subexpression elimination. All of these are left to the programmer, or to LuaJIT (Chapter 7).

## 4.7 What accesses cost

The listing tells you what instructions a line runs; a measurement tells you what they cost. This loop measures common accesses with the cost of an empty loop subtracted:

```lua
-- What each kind of access costs, in a 20-million-iteration loop.
-- Best of seven runs; the empty loop is subtracted so only the access remains.
local N = 20000000
local function best(f)
  local b = math.huge
  for _ = 1, 7 do local t0 = os.clock(); f(); b = math.min(b, os.clock() - t0) end
  return b
end
G = 1
local up = 1
local obj = { field = 1, pos = { 1, 2 } }
local base = best(function() local s = 0; for _ = 1, N do s = s + 1 end end)
local function row(label, f)
  local ns = math.max(0, (best(f) - base) / N * 1e9)   -- noise can push tiny costs below 0
  print(string.format("%-28s %3.0f ns", label, ns))
end
row("local", function() local s, l = 0, 1; for _ = 1, N do s = s + l end end)
row("upvalue", function() local s = 0; for _ = 1, N do s = s + up end end)
row("global (_ENV field)", function() local s = 0; for _ = 1, N do s = s + G end end)
row("table field obj.field", function() local s = 0; for _ = 1, N do s = s + obj.field end end)
row("nested obj.pos[2]", function() local s = 0; for _ = 1, N do s = s + obj.pos[2] end end)
row("math.floor(x) via global", function() local s = 0; for _ = 1, N do s = s + math.floor(1.5) end end)
local floor = math.floor
row("floor(x) via local", function() local s = 0; for _ = 1, N do s = s + floor(1.5) end end)
row("x // 1 operator", function() local s, x = 0, 1.5; for _ = 1, N do s = s + x // 1 end end)
```

Output (Lua 5.5):

```text
local                          1 ns
upvalue                        1 ns
global (_ENV field)            3 ns
table field obj.field          7 ns
nested obj.pos[2]             10 ns
math.floor(x) via global      21 ns
floor(x) via local            15 ns
x // 1 operator                4 ns
```

Output (Lua 5.4):

```text
local                          0 ns
upvalue                        1 ns
global (_ENV field)            2 ns
table field obj.field          2 ns
nested obj.pos[2]              5 ns
math.floor(x) via global      15 ns
floor(x) via local            17 ns
x // 1 operator                3 ns
```

Treat the numbers as an order of magnitude; at a few nanoseconds, noise of a nanosecond or two is normal, and you should not read the two columns as a race between versions. (The 5.5 interpreter here runs inside a Python extension, built with different compiler settings from the standalone 5.4.) The pattern is stable:

- Locals cost almost nothing. Upvalues, table fields and globals cost a few nanoseconds; a global is a table lookup through `_ENV`.
- **Function calls dominate.** Calling `math.floor` cost 10 to 25 ns, several times any variable access, and caching `math.floor` in a local saved only the lookup of `math` and `floor`, not the call.
- An operator that does the same work (`x // 1`) avoided the call entirely.

So the classic advice "cache globals in locals" is true but small. The larger win is to avoid calls in the innermost loop, either by using an operator or by restructuring so the call happens once per batch.

## 4.8 Binary chunks

`string.dump(f)` returns the precompiled form of a Lua function, and `load` accepts it back. `luac -o` does the same for whole files. Binary chunks skip parsing, can omit debug information and hide source text from casual inspection:

```lua
-- Precompiled chunks: string.dump, stripping, and loading binary code.
local src = [[
local function fib(n) if n < 2 then return n end return fib(n-1) + fib(n-2) end
return fib(20)
]]
local f = assert(load(src, "=fib"))
local full = string.dump(f)
local stripped = string.dump(f, true)          -- drop line info and local names
print("source bytes:", #src)
print("binary, with debug info:", #full)
print("binary, stripped:", #stripped)
print("result from binary:", load(stripped, "=fib", "b")())
-- A loader that refuses binary chunks protects you from malformed bytecode.
print(load(stripped, "=fib", "t"))
```

Output (Lua 5.5):

```text
source bytes:	95
binary, with debug info:	212
binary, stripped:	166
result from binary:	6765
nil	attempt to load a binary chunk (mode is 't')
```

Output (Lua 5.4):

```text
source bytes:	95
binary, with debug info:	199
binary, stripped:	154
result from binary:	6765
nil	attempt to load a binary chunk (mode is 't')
```

Two cautions:

1. **Binary chunks are not portable** across Lua versions (5.4 and 5.5 use different formats) and may differ between builds with different number types or word sizes. Ship source, or build per target.
2. **Never load a binary chunk you did not produce.** The loader checks the format header but cannot verify that bytecode is well formed, and malicious bytecode can crash the interpreter or worse. Pass mode `"t"` to `load` for anything that comes from outside, as the last line does. Chapter 11 makes this a rule of the sandbox.

Lua 5.5 adds a refinement for embedded systems: when a host loads a binary chunk from memory it promises to keep, Lua can point string constants and other structures directly into that memory instead of copying them (the readme's "static binaries"), which saves RAM on small devices.

## 4.9 Reading a listing to answer a question

The skill this chapter teaches is to settle performance arguments quickly. Three examples:

- *"Is `local x <const> = 5` faster than `local x = 5`?"* In a listing, the `<const>` version has no register and no `MOVE`; uses become immediates or constants. Yes, slightly, and it can never be reassigned by mistake.
- *"Does `obj:method()` cost more than `obj.method(obj)`?"* `SELF` does the field lookup and the copy in one instruction; the explicit form uses `GETFIELD` and `MOVE`. The colon form is marginally cheaper and never worse.
- *"Is `s = s .. x` in a loop slow?"* Each iteration runs `CONCAT`, which creates a new string of growing length: O(*n*²) bytes copied overall. Collect pieces in a table and call `table.concat` once.

When a listing does not settle the question, measure, as Chapter 6 explains.

## 4.10 Differences in Lua 5.5

Lua 5.5's instruction set is a superset of 5.4's with a few changes you may see in its listings:

- `GETVARG` reads an element of a named vararg table directly from the vararg area, which is how 5.5 avoids building the table (Section 3.6).
- `ERRNNIL` supports global declarations: it raises an error if a global that is being declared already holds a non-nil value.
- `NEWTABLE` and `SETLIST` take variable-sized operands (`vB`, `vC` in the source), supporting the readme's "more levels for constructors".

Everything else in this chapter applies unchanged.

## 4.11 Common mistakes

- **Assuming the compiler removes repeated lookups.** It does not; hoist `e.pos` or `self.items` into a local when used repeatedly in a hot path.
- **Assuming dead code disappears.** `if DEBUG then` with a global `DEBUG` costs a global lookup and a test every time. Use a `<const>` local or strip debug code before shipping.
- **Building strings with `..` in a loop.** Use `table.concat`.
- **Loading untrusted binary chunks.** Always pass mode `"t"`.
- **Shipping bytecode across versions.** The format changes with every minor version.

## 4.12 Summary

Lua runs a register-based VM with 32-bit instructions. Locals live in registers; globals are lookups through the `_ENV` upvalue. Specialised instructions handle constant keys, small integers and immediate operands, and every arithmetic instruction is paired with a metamethod fallback that runs only for non-numbers. Comparisons are test-and-skip pairs; `and` and `or` are tests and jumps. Numeric `for` loops precompute their trip count; generic `for` loops call the iterator every step. The compiler folds numeric constants and `<const>` locals but does no common-subexpression elimination, inlining or dead-code removal. Binary chunks load fast but are version-specific and unsafe from untrusted sources.

## Exercises

1. Compile `local function f(t) return t.a.b.c + t.a.b.d end` and count the `GETFIELD` instructions. Rewrite it to use the fewest possible, and confirm with `luac -l`.
2. Compare the listings for `for i = 1, n do ... end` and `local i = 1 while i <= n do ... i = i + 1 end`. How many instructions does each spend per iteration on loop control?
3. Write a function that checks a value against ten string constants with a chain of `if x == "a" then ... elseif ...`, and a second version that looks the value up in a table of handlers. Read both listings and measure both with 1 and with 10 matching cases. When does the table win?
4. Show with a listing that `local DEBUG <const> = false; if DEBUG then print("x") end` still emits code in 5.4. Then propose a way to remove debug code entirely before shipping (hint: a build step that runs over the source).
5. Use `string.dump` and `load` to write `roundtrip(f)` that returns a copy of a Lua function with no upvalues. What happens if `f` has upvalues, and why?
