from database import (
    fetch_employees,
    insert_employee,
    update_employee,
    delete_employee,
    search_employee
)

def display_employees():
    employees = fetch_employees()
    if not employees:
        print("No employees found.")
        return
    print("\nID | Emp_ID | Name | Department | Type | Basic | Hourly | Hours | Allowance | Deduction | Net")
    for emp in employees:
        print(emp)

def add_employee():
    emp_id = input("Employee ID: ")
    name = input("Name: ")
    department = input("Department: ")
    emp_type = input("Type (Full-time/Part-time): ")
    basic = float(input("Basic Salary: "))
    hourly = float(input("Hourly Rate: "))
    hours = float(input("Hours Worked: "))
    allowance = float(input("Allowance: "))
    deduction = float(input("Deduction: "))
    net = float(input("Net Salary: "))
    
    success = insert_employee(emp_id, name, department, emp_type, basic, hourly, hours, allowance, deduction, net)
    print("Employee added!" if success else "Failed to add employee.")

def update_existing_employee():
    id = int(input("Enter the ID of the employee to update: "))
    emp_id = input("New Employee ID: ")
    name = input("New Name: ")
    department = input("New Department: ")
    emp_type = input("New Type: ")
    basic = float(input("New Basic Salary: "))
    hourly = float(input("New Hourly Rate: "))
    hours = float(input("New Hours Worked: "))
    allowance = float(input("New Allowance: "))
    deduction = float(input("New Deduction: "))
    net = float(input("New Net Salary: "))
    
    success = update_employee(id, emp_id, name, department, emp_type, basic, hourly, hours, allowance, deduction, net)
    print("Employee updated!" if success else "Failed to update employee.")

def delete_existing_employee():
    id = int(input("Enter the ID of the employee to delete: "))
    success = delete_employee(id)
    print("Employee deleted!" if success else "Failed to delete employee.")

def search_employees():
    term = input("Enter search term: ")
    results = search_employee(term)
    if not results:
        print("No results found.")
        return
    print("\nSearch results:")
    for emp in results:
        print(emp)

def main_menu():
    while True:
        print("\n=== Payroll System Menu ===")
        print("1. Display all employees")
        print("2. Add employee")
        print("3. Update employee")
        print("4. Delete employee")
        print("5. Search employee")
        print("6. Exit")
        choice = input("Select an option: ")
        
        if choice == "1":
            display_employees()
        elif choice == "2":
            add_employee()
        elif choice == "3":
            update_existing_employee()
        elif choice == "4":
            delete_existing_employee()
        elif choice == "5":
            search_employees()
        elif choice == "6":
            print("Exiting...")
            break
        else:
            print("Invalid option. Try again.")

if __name__ == "__main__":
    main_menu()