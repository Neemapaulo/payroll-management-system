class Employee:
    def __init__(self, emp_id, name, department):
        self.emp_id = emp_id
        self.name = name
        self.department = department
        self.allowances = []
        self.deductions = []

    def add_allowance(self, allowance):
        self.allowances.append(allowance)

    def add_deduction(self, deduction):
        self.deductions.append(deduction)

    def calculate_total_allowance(self):
        return sum(a.get_amount() for a in self.allowances)

    def calculate_total_deduction(self):
        return sum(d.get_amount() for d in self.deductions)

    def calculate_salary(self):
        pass


class PermanentEmployee(Employee):
    def __init__(self, emp_id, name, department, basic_salary):
        super().__init__(emp_id, name, department)
        self.basic_salary = basic_salary

    def calculate_salary(self):
        gross_salary = self.basic_salary + self.calculate_total_allowance()
        net_salary = gross_salary - self.calculate_total_deduction()
        return net_salary


class ContractEmployee(Employee):
    def __init__(self, emp_id, name, department, hourly_rate, hours_worked):
        super().__init__(emp_id, name, department)
        self.hourly_rate = hourly_rate
        self.hours_worked = hours_worked

    def calculate_salary(self):
        basic_pay = self.hourly_rate * self.hours_worked
        gross_salary = basic_pay + self.calculate_total_allowance()
        net_salary = gross_salary - self.calculate_total_deduction()
        return net_salary
