# Code outline

Prints the classes, functions and methods of source files with their line numbers, so an agent reads only the part it needs. Use it before opening a large file or to find where a symbol is defined (signatures, symbols, structure; Python, C#, TypeScript, JavaScript, Java, Go, Rust, PHP).

```bash
python3 tool.py PATH [--find NAME] [--limit N]
```

For the [sample](sample/), `python3 ../tool.py src` prints:

```text
src/Order.cs (13 lines)
     1 namespace Shop;
     3 public sealed class Order : IOrder
     6     public decimal Total(int tax)
    12     private static async Task<int> SaveAsync(Order o)
src/main.go (4 lines)
     3 func main()
src/shop.py (7 lines)
     1 class Cart
     2   def add(self, item: str, n: int=1) -> None
     6 async def pay(cart)
src/web.ts (10 lines)
     1 export interface Item { id: string }
     3 export const price = (i: Item)
     5 class View
     6   render(x: number): void
12 definitions
```

- **Gives:** one line per definition: line number and signature.
- **Not for:** resolving calls or types; only Python is parsed, the rest is read by patterns.
- **Keep in mind:** functions inside functions are left out, and unusual formatting can hide a definition outside Python.
- It only reads and uses no network. `python3 tool.py --help` lists its options.
