from engine import legacy_buggy_total, calculate_total

expected = 855.00
before_fix = legacy_buggy_total(1000, 0.10, 0.05)
after_fix = calculate_total(1000, 0.10, 0.05)

print(f"Expected total: {expected:.2f}")
print(f"Before fix (defective): {before_fix:.2f}")
print(f"After fix: {after_fix:.2f}")
print("Before-fix regression assertion:", "FAIL" if before_fix != expected else "PASS")
print("After-fix regression assertion:", "PASS" if after_fix == expected else "FAIL")
