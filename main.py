from functions import greet, add, subtract, hasDuplicate

print("Hello, World!")
print(greet("Alice"))
print(f"5 + 3 = {add(5, 3)}")
print(f"10 - 4 = {subtract(10, 4)}")

# Test hasDuplicate
print("\nTesting hasDuplicate:")
print(f"[1, 2, 3, 4] has duplicate: {hasDuplicate([1, 2, 3, 4])}")
print(f"[1, 2, 2, 3] has duplicate: {hasDuplicate([1, 2, 2, 3])}")
print(f"[5, 5, 5] has duplicate: {hasDuplicate([5, 5, 5])}")
print(f"[] has duplicate: {hasDuplicate([])}")

