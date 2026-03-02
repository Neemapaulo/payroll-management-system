class Payslip:
    def __init__(self, employee):
        self.employee = employee

    def generate_payslip(self):
        payslip_text = f"""
        ------------------------------
              EMPLOYEE PAYSLIP
        ------------------------------
        Employee ID: {self.employee.emp_id}
        Name: {self.employee.name}
        Department: {self.employee.department}

        Basic Salary: {self.get_basic_salary()}
        Total Allowance: {self.employee.calculate_total_allowance()}
        Total Deduction: {self.employee.calculate_total_deduction()}

        Net Salary: {self.employee.calculate_salary()}
        ------------------------------
        """
        return payslip_text

    def get_basic_salary(self):
        if hasattr(self.employee, "basic_salary"):
            return self.employee.basic_salary
        else:
            return self.employee.hourly_rate * self.employee.hours_worked
