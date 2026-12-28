import builtins
from insurance_management_system import premium, check_claim

print("TEST FILE STARTED")
print("Functions Imported Successfully")

print("Low Premium:", premium(100000, "low"))
print("High Premium:", premium(200000, "high"))

print("Normal Claim:", check_claim(20000, 100000))
print("Zero Claim:", check_claim(0, 100000))

print("TESTING COMPLETED")