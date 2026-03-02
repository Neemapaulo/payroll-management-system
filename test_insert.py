from database import insert_employee

success = insert_employee(
    emp_id="EMP001",
    name="John Doe",
    department="HR",
    emp_type="Full-time",
    basic=50000,
    hourly=0,
    hours=0,
    allowance=5000,
    deduction=2000,
    net=53000
)
insert_employee(
    emp_id="EMP002",
    name="Jane Smith",
    department="Finance",
    emp_type="Part-time",
    basic=30000,
    hourly=0,
    hours=0,
    allowance=2000,
    deduction=1000,
    net=31000
)

print("Insert successful:", success)