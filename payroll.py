class Payroll:
    def __init__(self):
        self.employees = []

    def add_employee(self, employee):
        self.employees.append(employee)

    def total_payroll(self):
        return sum(emp.calculate_salary() for emp in self.employees)

    def total_allowances(self):
        return sum(emp.calculate_total_allowance() for emp in self.employees)

    def total_deductions(self):
        return sum(emp.calculate_total_deduction() for emp in self.employees)

    def generate_summary(self):
        summary = f"""
        ==============================
              PAYROLL SUMMARY
        ==============================
        Total Employees: {len(self.employees)}
        Total Allowances: {self.total_allowances()}
        Total Deductions: {self.total_deductions()}
        Total Net Payroll: {self.total_payroll()}
        ==============================
        """
        return summary
